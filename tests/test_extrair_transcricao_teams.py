"""Testes unitários para o extrator de transcrições do Microsoft Teams."""
from __future__ import annotations

import json
import sys
import zipfile
from pathlib import Path

import pytest

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import extrair_transcricao_teams as teams_ext


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("0:04", 4),
        ("26:29", 1589),
        ("1:02:05", 3725),
        ("00:01:15.450", 75),
        ("00:01:15,450", 75),
        ("PT26M29.12S", 1589),
        ("PT1H2M3S", 3723),
        ("", None),
        ("abc", None),
        ("12", None),
        ("99:99", None),
        ("1:65:00", None),
    ],
)
def test_parse_timestamp_to_seconds_formats(raw: str, expected: int | None) -> None:
    """Valida conversão de múltiplos formatos de timestamp para segundos inteiros."""
    assert teams_ext.parse_timestamp_to_seconds(raw) == expected


def test_parse_vtt_teams_voice_tags() -> None:
    """Extrai cues WebVTT com tags <v Speaker>, múltiplas linhas e ignorando blocos NOTE."""
    vtt = (
        "\ufeffWEBVTT\n\n"
        "NOTE Gerado pelo Microsoft Stream\n\n"
        "1\n"
        "00:00:04.120 --> 00:00:09.500\n"
        "<v Victor Rubinec>Bom, você me passou a tarefa\n"
        "de fazer o agente de testes.</v>\n\n"
        "2\n"
        "00:00:34.000 --> 00:00:37.200\n"
        "<v Afonso Amor>É como se fosse um agente por tela?</v>\n\n"
        "3\n"
        "00:01:10.000 --> 00:01:14.000\n"
        "Victor Rubinec: Não, ele mapeia 17 telas.\n"
    )
    entries = teams_ext.parse_vtt(vtt)
    assert len(entries) == 3
    assert entries[0] == teams_ext.TranscriptEntry(
        speaker="Victor Rubinec",
        timestamp="0:04",
        seconds=4,
        text="Bom, você me passou a tarefa de fazer o agente de testes.",
    )
    assert entries[1].speaker == "Afonso Amor"
    assert entries[1].seconds == 34
    assert entries[2].speaker == "Victor Rubinec"
    assert entries[2].text == "Não, ele mapeia 17 telas."


def test_parse_teams_json_entries() -> None:
    """Extrai entradas de JSON do Teams/Stream e ignora payloads não relacionados."""
    payload = {
        "entries": [
            {
                "speakerDisplayName": "Victor Rubinec",
                "startOffset": "PT0M4.5S",
                "text": "Ele interage com 17 telas.",
            },
            {
                "speakerDisplayName": "Afonso Amor",
                "startOffset": "00:26:29.000",
                "spokenText": "Foca na ETL e depois volta.",
            },
        ]
    }
    entries = teams_ext.parse_teams_json(payload)
    assert len(entries) == 2
    assert entries[0].timestamp == "0:04"
    assert entries[1].speaker == "Afonso Amor"
    assert entries[1].seconds == 1589
    assert entries[1].text == "Foca na ETL e depois volta."

    assert teams_ext.parse_teams_json({"status": "ok", "items": [{"id": 1}]}) == []


def test_parse_dom_text_teams_format() -> None:
    """Interpreta texto do DOM do Teams filtrando aviso de IA e blocos consecutivos."""
    raw = (
        "O conteúdo gerado por IA pode estar incorreto\n"
        "Victor Rubinec\n"
        "0:04\n"
        "Bom, você me passou a tarefa.\n"
        "Ele mapeou 17 telas.\n"
        "Afonso Amor\n"
        "0:34\n"
        "É como se fosse um agente por tela?\n"
        "Victor Rubinec\n"
        "0:38\n"
        "Não, ele tem as telas mapeadas.\n"
    )
    entries = teams_ext.parse_dom_text(raw)
    assert len(entries) == 3
    assert entries[0].speaker == "Victor Rubinec"
    assert entries[0].text == "Bom, você me passou a tarefa. Ele mapeou 17 telas."
    assert entries[1].timestamp == "0:34"
    assert entries[2].seconds == 38


def test_merge_and_deduplicate_overlapping_scroll_batches() -> None:
    """Mescla snapshots sobrepostos do scroll preservando ordem e fala mais completa."""
    b1 = [
        teams_ext.TranscriptEntry("Victor Rubinec", "0:04", 4, "Primeira fala completa."),
        teams_ext.TranscriptEntry("Afonso Amor", "0:34", 34, "Pergunta inicial"),
    ]
    b2 = [
        teams_ext.TranscriptEntry("Afonso Amor", "0:34", 34, "Pergunta inicial sobre o agente"),
        teams_ext.TranscriptEntry("Victor Rubinec", "1:15", 75, "Resposta detalhada do fluxo."),
    ]
    b3 = [
        teams_ext.TranscriptEntry("Victor Rubinec", "1:15", 75, "Resposta detalhada"),
        teams_ext.TranscriptEntry("Afonso Amor", "2:00", 120, "Fechado, vamos priorizar ETL."),
    ]
    merged = teams_ext.merge_and_deduplicate([b1, b2, b3])
    assert [e.seconds for e in merged] == [4, 34, 75, 120]
    assert merged[1].text == "Pergunta inicial sobre o agente"
    assert merged[2].text == "Resposta detalhada do fluxo."


def test_detect_gaps_flags_virtualization_jump() -> None:
    """Detecta salto temporal suspeito (ex.: 0:55 -> 26:29)."""
    entries = [
        teams_ext.TranscriptEntry("Victor Rubinec", "0:04", 4, "Início."),
        teams_ext.TranscriptEntry("Victor Rubinec", "0:55", 55, "Vou compartilhar."),
        teams_ext.TranscriptEntry("Afonso Amor", "26:29", 1589, "Beleza."),
    ]
    gaps = teams_ext.detect_gaps(entries, threshold_seconds=90)
    assert len(gaps) == 1
    assert gaps[0]["from_ts"] == "0:55"
    assert gaps[0]["to_ts"] == "26:29"
    assert gaps[0]["gap_seconds"] == 1534


def test_parse_docx_synthetic(tmp_path: Path) -> None:
    """Lê transcrição de um arquivo .docx mínimo gerado em disco."""
    xml_doc = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
        "<w:body>"
        "<w:p><w:r><w:t>O conteúdo gerado por IA pode estar incorreto</w:t></w:r></w:p>"
        "<w:p><w:r><w:t>Victor Rubinec</w:t></w:r></w:p>"
        "<w:p><w:r><w:t>0:04</w:t></w:r></w:p>"
        "<w:p><w:r><w:t>Apresentando as 17 telas mapeadas.</w:t></w:r></w:p>"
        "<w:p><w:r><w:t>Afonso Amor</w:t></w:r></w:p>"
        "<w:p><w:r><w:t>0:52</w:t></w:r></w:p>"
        "<w:p><w:r><w:t>Pode compartilhar a tela.</w:t></w:r></w:p>"
        "</w:body>"
        "</w:document>"
    )
    docx_path = tmp_path / "reuniao.docx"
    with zipfile.ZipFile(docx_path, "w") as zf:
        zf.writestr("word/document.xml", xml_doc.encode("utf-8"))

    entries = teams_ext.parse_docx(docx_path)
    assert len(entries) == 2
    assert entries[0].speaker == "Victor Rubinec"
    assert entries[0].text == "Apresentando as 17 telas mapeadas."
    assert entries[1].speaker == "Afonso Amor"
    assert entries[1].seconds == 52


def test_save_outputs_creates_md_json_and_vtt(tmp_path: Path) -> None:
    """Valida gravação de .md, .json e .vtt com metadados, resumo, gaps e quebras LF."""
    entries = [
        teams_ext.TranscriptEntry("Victor Rubinec", "0:55", 55, "Compartilhando tela."),
        teams_ext.TranscriptEntry("Afonso Amor", "26:29", 1589, "Foca na ETL."),
    ]
    gaps = teams_ext.detect_gaps(entries, threshold_seconds=90)
    saved = teams_ext.save_outputs(
        output_dir=tmp_path,
        title="Apresentação Agente de Teste",
        entries=entries,
        url="https://teams.microsoft.com/l/meetingrecap?example=1",
        method="network_vtt",
        summary_text="Prioridade imediata: finalizar ETL no K8s.",
        gaps=gaps,
        raw_vtt="WEBVTT\n\n00:00:55.000 --> 00:00:58.000\n<v Victor Rubinec>Compartilhando tela.</v>\n",
    )

    assert set(saved) == {"markdown", "json", "vtt"}
    md_bytes = saved["markdown"].read_bytes()
    assert b"\r\n" not in md_bytes

    md_text = md_bytes.decode("utf-8")
    assert "# Transcrição — Apresentação Agente de Teste" in md_text
    assert "Afonso Amor, Victor Rubinec" in md_text
    assert "Aviso de Continuidade" in md_text
    assert "1534s" in md_text
    assert "## Resumo e Notas de IA" in md_text
    assert "- **[26:29] Afonso Amor:** Foca na ETL." in md_text

    json_data = json.loads(saved["json"].read_text(encoding="utf-8"))
    assert json_data["total_entries"] == 2
    assert json_data["method"] == "network_vtt"
    assert len(json_data["gaps"]) == 1
    assert saved["vtt"].read_text(encoding="utf-8").startswith("WEBVTT")


def test_cli_offline_file_mode(tmp_path: Path) -> None:
    """Valida execução CLI em modo offline (--arquivo .vtt)."""
    vtt_file = tmp_path / "sample.vtt"
    vtt_file.write_text(
        "WEBVTT\n\n00:00:10.000 --> 00:00:14.000\n<v Victor Rubinec>Teste CLI offline.</v>\n",
        encoding="utf-8",
    )
    out_dir = tmp_path / "out"
    rc = teams_ext.main(["--arquivo", str(vtt_file), "--saida", str(out_dir), "--titulo", "Reunião Piloto"])
    assert rc == 0
    md_files = list(out_dir.glob("*.md"))
    assert len(md_files) == 1
    assert "Teste CLI offline." in md_files[0].read_text(encoding="utf-8")


def test_parse_dom_text_sharepoint_stream_spoken_timestamps() -> None:
    """Filtra durações por extenso e prefixos de acessibilidade do SharePoint Stream."""
    raw = (
        "Victor Rubinec\n"
        "0 minutos 4 segundos\n"
        "0:04\n"
        "Victor Rubinec 0 minutos 4 segundos Bye.\n"
        "Victor Rubinec 0 minutos 7 segundos Bom, você me passou a tarefa.\n"
        "Afonso Amor\n"
        "0 minutos 34 segundos\n"
        "0:34\n"
        "Afonso Amor 0 minutos 34 segundos É como se fosse um agente por tela?\n"
        "Victor Rubinec\n"
        "1 minuto\n"
        "1:00\n"
        "Victor Rubinec 1 minuto Sim.\n"
    )
    entries = teams_ext.parse_dom_text(raw)
    assert len(entries) == 3
    assert sorted({e.speaker for e in entries}) == ["Afonso Amor", "Victor Rubinec"]
    assert entries[0].speaker == "Victor Rubinec"
    assert entries[0].text == "Bye. Bom, você me passou a tarefa."
    assert entries[1].speaker == "Afonso Amor"
    assert entries[1].text == "É como se fosse um agente por tela?"
    assert entries[2].speaker == "Victor Rubinec"
    assert entries[2].text == "Sim."
