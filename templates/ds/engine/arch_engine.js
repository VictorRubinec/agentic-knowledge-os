/**
 * Knowledge OS — Motor de Diagramas Estruturais v2 (ELK.js + Rough.js)
 * Suporta aninhamento recursivo (compound graphs), roteamento ortogonal
 * sem colisão, paleta semântica 60-30-10 e estética Excalidraw determinística.
 */
(function () {
  const SVG_NS = "http://www.w3.org/2000/svg";
  const SKETCH_FONT = "'Patrick Hand', 'Segoe Print', 'Comic Sans MS', cursive";

  // Paleta Semântica 60-30-10
  const PALETTE = {
    container_0: { fill: "#f8fafc", stroke: "#94a3b8", title: "#334155" },
    container_1: { fill: "#f1f5f9", stroke: "#64748b", title: "#1e293b" },
    container_2: { fill: "#e2e8f0", stroke: "#475569", title: "#0f172a" },
    core: {
      fill: "#eff6ff",
      stroke: "#2563eb",
      title: "#0f172a",
      sub: "#475569",
    },
    data: {
      fill: "#ecfdf5",
      stroke: "#059669",
      title: "#064e3b",
      sub: "#475569",
    },
    event: {
      fill: "#fffbeb",
      stroke: "#d97706",
      title: "#78350f",
      sub: "#57534e",
    },
    actor: {
      fill: "#fafafa",
      stroke: "#3f3f46",
      title: "#09090b",
      sub: "#52525b",
    },
    security: {
      fill: "#fef2f2",
      stroke: "#dc2626",
      title: "#7f1d1d",
      sub: "#52525b",
    },
  };

  const ICONS = {
    user: '<path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/>',
    globe:
      '<circle cx="12" cy="12" r="10"/><line x1="2" y1="12" x2="22" y2="12"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/>',
    shield: '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>',
    network:
      '<rect x="16" y="16" width="6" height="6" rx="1"/><rect x="2" y="16" width="6" height="6" rx="1"/><rect x="9" y="2" width="6" height="6" rx="1"/><path d="M5 16v-3a1 1 0 0 1 1-1h12a1 1 0 0 1 1 1v3"/><path d="M12 12V8"/>',
    server:
      '<rect x="2" y="2" width="20" height="8" rx="2"/><rect x="2" y="14" width="20" height="8" rx="2"/><line x1="6" y1="6" x2="6.01" y2="6"/><line x1="6" y1="18" x2="6.01" y2="18"/>',
    database:
      '<ellipse cx="12" cy="5" rx="9" ry="3"/><path d="M3 5v14c0 1.66 4 3 9 3s9-1.34 9-3V5"/><path d="M3 12c0 1.66 4 3 9 3s9-1.34 9-3"/>',
    bolt: '<polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/>',
    bucket:
      '<path d="M21 8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16Z"/><path d="m3.3 7 8.7 5 8.7-5"/><path d="M12 22V12"/>',
    queue:
      '<line x1="8" y1="6" x2="21" y2="6"/><line x1="8" y1="12" x2="21" y2="12"/><line x1="8" y1="18" x2="21" y2="18"/><line x1="3" y1="6" x2="3.01" y2="6"/><line x1="3" y1="12" x2="3.01" y2="12"/><line x1="3" y1="18" x2="3.01" y2="18"/>',
    lambda: '<path d="M4 19L10 5l6 14"/><path d="M7 13h6"/>',
  };

  function svgEl(tag, attrs, textContent) {
    const el = document.createElementNS(SVG_NS, tag);
    if (attrs) {
      for (const [k, v] of Object.entries(attrs)) {
        if (v !== undefined && v !== null) el.setAttribute(k, String(v));
      }
    }
    if (textContent !== undefined) el.textContent = textContent;
    return el;
  }

  function toElkNode(node, defaultDir, depth, forceAdaptive) {
    const isContainer =
      Array.isArray(node.children) && node.children.length > 0;
    if (isContainer) {
      const childDir = forceAdaptive
        ? defaultDir === "DOWN"
          ? "RIGHT"
          : "DOWN"
        : node.direction || defaultDir;
      return {
        id: String(node.id),
        _meta: node,
        layoutOptions: {
          "elk.padding": "[top=30,left=12,bottom=12,right=12]",
          "elk.direction": childDir,
          "elk.spacing.nodeNode": "14",
          "elk.layered.spacing.nodeNodeBetweenLayers": "28",
        },
        children: node.children.map((c) =>
          toElkNode(c, childDir, depth + 1, forceAdaptive),
        ),
      };
    }

    const title = String(node.title || node.id || "");
    const sub = String(node.subtitle || "");
    const maxLen = Math.max(title.length, sub.length * 0.85);
    const width = Math.min(186, Math.max(134, Math.round(maxLen * 7.0 + 40)));
    const height = sub ? 52 : 40;

    return {
      id: String(node.id),
      width,
      height,
      _meta: node,
    };
  }

  function buildElkGraph(spec, resolvedDir, forceAdaptive) {
    const dir = resolvedDir || "RIGHT";
    const children = (spec.nodes || []).map((n) =>
      toElkNode(n, dir, 0, !!forceAdaptive),
    );
    const edges = (spec.edges || []).map((e, idx) => {
      const lbl = e.label ? String(e.label) : "";
      return {
        id: e.id || "e_" + idx,
        sources: [String(e.from)],
        targets: [String(e.to)],
        labels: lbl
          ? [
              {
                text: lbl,
                width: Math.max(32, lbl.length * 6.8 + 12),
                height: 19,
              },
            ]
          : [],
        _meta: e,
      };
    });

    return {
      id: "root",
      layoutOptions: {
        "elk.algorithm": "layered",
        "elk.direction": dir,
        "elk.edgeRouting": "ORTHOGONAL",
        "elk.hierarchyHandling": "INCLUDE_CHILDREN",
        "elk.spacing.nodeNode": "16",
        "elk.layered.spacing.nodeNodeBetweenLayers": "36",
        "elk.spacing.edgeNode": "12",
        "elk.spacing.edgeEdge": "10",
        "elk.layered.crossingMinimization.strategy": "LAYER_SWEEP",
        "elk.edgeLabels.placement": "CENTER",
        "elk.padding": "[top=8,left=8,bottom=8,right=8]",
      },
      children,
      edges,
    };
  }

  function drawCylinder(rc, x, y, w, h, pal, seed) {
    const ry = 7;
    const bodyPath =
      `M ${x} ${y + ry} L ${x} ${y + h - ry} ` +
      `A ${w / 2} ${ry} 0 0 0 ${x + w} ${y + h - ry} ` +
      `L ${x + w} ${y + ry} Z`;
    const g = svgEl("g");
    g.appendChild(
      rc.path(bodyPath, {
        roughness: 1.0,
        bowing: 0.6,
        stroke: pal.stroke,
        strokeWidth: 1.5,
        fill: pal.fill,
        fillStyle: "hachure",
        hachureGap: 9,
        fillWeight: 0.5,
        seed,
      }),
    );
    g.appendChild(
      rc.ellipse(x + w / 2, y + ry, w, ry * 2, {
        roughness: 0.9,
        stroke: pal.stroke,
        strokeWidth: 1.5,
        fill: "#ffffff",
        fillStyle: "solid",
        seed: seed + 1,
      }),
    );
    return g;
  }

  function buildSeparateElkGraph(spec, rootDir) {
    const dir = rootDir || "DOWN";

    function buildNode(node, parentDir) {
      const isContainer =
        Array.isArray(node.children) && node.children.length > 0;
      if (isContainer) {
        const myDir =
          node.direction || (parentDir === "DOWN" ? "RIGHT" : "DOWN");
        return {
          id: String(node.id),
          layoutOptions: {
            "elk.algorithm": "layered",
            "elk.direction": myDir,
            "elk.edgeRouting": "ORTHOGONAL",
            "elk.padding": "[top=30,left=12,bottom=12,right=12]",
            "elk.spacing.nodeNode": "14",
            "elk.layered.spacing.nodeNodeBetweenLayers": "28",
            "elk.spacing.edgeNode": "12",
            "elk.spacing.edgeEdge": "10",
            "elk.edgeLabels.placement": "CENTER",
          },
          children: node.children.map((c) => buildNode(c, myDir)),
          edges: [],
        };
      }
      const title = String(node.title || node.id || "");
      const sub = String(node.subtitle || "");
      const maxLen = Math.max(title.length, sub.length * 0.85);
      return {
        id: String(node.id),
        width: Math.min(186, Math.max(134, Math.round(maxLen * 7.0 + 40))),
        height: sub ? 52 : 40,
      };
    }

    const rootNode = {
      id: "root",
      layoutOptions: {
        "elk.algorithm": "layered",
        "elk.direction": dir,
        "elk.edgeRouting": "ORTHOGONAL",
        "elk.hierarchyHandling": "SEPARATE_CHILDREN",
        "elk.spacing.nodeNode": "16",
        "elk.layered.spacing.nodeNodeBetweenLayers": "36",
        "elk.spacing.edgeNode": "12",
        "elk.spacing.edgeEdge": "10",
        "elk.edgeLabels.placement": "CENTER",
        "elk.padding": "[top=8,left=8,bottom=8,right=8]",
      },
      children: (spec.nodes || []).map((n) => buildNode(n, dir)),
      edges: [],
    };

    // Mapear caminho de ancestrais e objetos de contêiner por ID
    const nodeById = {};
    const pathById = {};
    function indexTree(node, path) {
      const curPath = [...path, node.id];
      nodeById[node.id] = node;
      pathById[node.id] = curPath;
      for (const c of node.children || []) {
        indexTree(c, curPath);
      }
    }
    indexTree(rootNode, []);

    // Alocar cada aresta no LCA (Lowest Common Ancestor) para compatibilidade com SEPARATE_CHILDREN
    (spec.edges || []).forEach((e, idx) => {
      const pSrc = pathById[String(e.from)];
      const pDst = pathById[String(e.to)];
      if (!pSrc || !pDst) return;

      let lcaIdx = 0;
      const minLen = Math.min(pSrc.length, pDst.length);
      while (lcaIdx + 1 < minLen && pSrc[lcaIdx + 1] === pDst[lcaIdx + 1]) {
        lcaIdx += 1;
      }
      const lcaId = pSrc[lcaIdx];
      const lcaNode = nodeById[lcaId];
      const srcTarget = pSrc[lcaIdx + 1] || pSrc[lcaIdx];
      const dstTarget = pDst[lcaIdx + 1] || pDst[lcaIdx];
      if (!lcaNode || srcTarget === dstTarget) return;

      const lbl = e.label ? String(e.label) : "";
      lcaNode.edges.push({
        id: e.id || "e_" + idx,
        sources: [srcTarget],
        targets: [dstTarget],
        labels: lbl
          ? [
              {
                text: lbl,
                width: Math.max(32, lbl.length * 6.8 + 12),
                height: 19,
              },
            ]
          : [],
      });
    });

    return rootNode;
  }

  async function renderDiagram(mountEl, elkInstance) {
    const raw = mountEl.getAttribute("data-arch-spec");
    if (!raw) return;
    const spec = JSON.parse(raw);

    // Mapa auxiliar de metadados (preservando _meta caso ELK remova campos custom)
    const metaById = {};
    function indexMeta(list) {
      for (const n of list || []) {
        metaById[String(n.id)] = n;
        if (n.children) indexMeta(n.children);
      }
    }
    indexMeta(spec.nodes);

    const edgeMetaById = {};
    (spec.edges || []).forEach((e, idx) => {
      edgeMetaById[e.id || "e_" + idx] = e;
    });

    const reqDir = spec.direction || "AUTO";
    const reqHier = spec.hierarchy || "AUTO";
    let layout;
    if (reqHier === "separate") {
      layout = await elkInstance.layout(
        buildSeparateElkGraph(spec, reqDir === "AUTO" ? "DOWN" : reqDir),
      );
    } else if (reqDir === "AUTO") {
      const layoutR = await elkInstance.layout(
        buildElkGraph(spec, "RIGHT", false),
      );
      if ((layoutR.width || 0) <= 880) {
        layout = layoutR;
      } else {
        const layoutSep = await elkInstance.layout(
          buildSeparateElkGraph(spec, "DOWN"),
        );
        layout = (layoutSep.width || 9999) <= 920 ? layoutSep : layoutR;
      }
    } else {
      layout = await elkInstance.layout(buildElkGraph(spec, reqDir, false));
    }

    const pad = 6;
    const totalW = Math.ceil((layout.width || 600) + pad * 2);
    const totalH = Math.ceil((layout.height || 300) + pad * 2);

    const svg = svgEl("svg", {
      width: "100%",
      style: `max-width: ${totalW}px; height: auto;`,
      viewBox: `0 0 ${totalW} ${totalH}`,
      role: "img",
    });

    const rc = rough.svg(svg);
    const gContainers = svgEl("g", { class: "arch-containers" });
    const gNodes = svgEl("g", { class: "arch-nodes" });
    const gEdges = svgEl("g", { class: "arch-edges" });
    const gLabels = svgEl("g", { class: "arch-labels" });

    const absPosById = { root: { x: pad, y: pad } };

    function walkNodes(node, ox, oy, depth, seedCounter) {
      for (const child of node.children || []) {
        const ax = ox + (child.x || 0);
        const ay = oy + (child.y || 0);
        absPosById[child.id] = { x: ax, y: ay };
        const meta = metaById[child.id] || {};
        const isContainer =
          Array.isArray(child.children) && child.children.length > 0;
        const seed = seedCounter.val++;

        if (isContainer) {
          const cKey = "container_" + Math.min(2, depth);
          const pal = PALETTE[cKey];
          const rect = rc.rectangle(ax, ay, child.width, child.height, {
            roughness: 0.95,
            bowing: 0.5,
            stroke: pal.stroke,
            strokeWidth: 1.35,
            strokeLineDash: depth > 0 ? [6, 4] : undefined,
            fill: pal.fill,
            fillStyle: "solid",
            seed,
          });
          gContainers.appendChild(rect);

          const titleTxt = meta.title || child.id;
          gContainers.appendChild(
            svgEl(
              "text",
              {
                x: ax + 10,
                y: ay + 20,
                "font-family": SKETCH_FONT,
                "font-size": 13.5,
                "font-weight": 700,
                fill: pal.title,
              },
              titleTxt,
            ),
          );
          walkNodes(child, ax, ay, depth + 1, seedCounter);
        } else {
          const role = meta.role || "core";
          const pal = PALETTE[role] || PALETTE.core;
          const isCylinder =
            meta.shape === "cylinder" ||
            (role === "data" && meta.shape !== "box");

          if (isCylinder) {
            gNodes.appendChild(
              drawCylinder(rc, ax, ay, child.width, child.height, pal, seed),
            );
          } else {
            gNodes.appendChild(
              rc.rectangle(ax, ay, child.width, child.height, {
                roughness: 1.1,
                bowing: 0.65,
                stroke: pal.stroke,
                strokeWidth: 1.5,
                fill: pal.fill,
                fillStyle: "hachure",
                hachureGap: 9,
                fillWeight: 0.5,
                seed,
              }),
            );
          }

          const titleY = isCylinder ? ay + 30 : ay + (meta.subtitle ? 23 : 25);
          const iconName =
            meta.icon ||
            (role === "data"
              ? "database"
              : role === "actor"
                ? "user"
                : "server");
          const iconPath = ICONS[iconName] || ICONS.server;

          const iconG = svgEl("g", {
            transform: `translate(${ax + 9}, ${titleY - 13}) scale(0.68)`,
            fill: "none",
            stroke: pal.stroke,
            "stroke-width": 2,
            "stroke-linecap": "round",
            "stroke-linejoin": "round",
          });
          iconG.innerHTML = iconPath;
          gNodes.appendChild(iconG);

          gNodes.appendChild(
            svgEl(
              "text",
              {
                x: ax + 30,
                y: titleY,
                "font-family": SKETCH_FONT,
                "font-size": 14.5,
                "font-weight": 700,
                fill: pal.title,
              },
              meta.title || child.id,
            ),
          );

          if (meta.subtitle) {
            gNodes.appendChild(
              svgEl(
                "text",
                {
                  x: ax + 30,
                  y: titleY + 15,
                  "font-family": SKETCH_FONT,
                  "font-size": 11.5,
                  fill: pal.sub,
                },
                meta.subtitle,
              ),
            );
          }
        }
      }
    }

    const seedCounter = { val: 42 };
    walkNodes(layout, pad, pad, 0, seedCounter);

    function walkEdges(node) {
      const containerOffset = absPosById[node.id] || { x: pad, y: pad };
      for (const edge of node.edges || []) {
        const emeta = edgeMetaById[edge.id] || {};
        const eox =
          edge.container && absPosById[edge.container]
            ? absPosById[edge.container].x
            : containerOffset.x;
        const eoy =
          edge.container && absPosById[edge.container]
            ? absPosById[edge.container].y
            : containerOffset.y;
        const dashed = emeta.style === "dashed";
        const seed = seedCounter.val++;

        for (const sec of edge.sections || []) {
          const pts = [
            [eox + sec.startPoint.x, eoy + sec.startPoint.y],
            ...(sec.bendPoints || []).map((bp) => [eox + bp.x, eoy + bp.y]),
            [eox + sec.endPoint.x, eoy + sec.endPoint.y],
          ];

          gEdges.appendChild(
            rc.linearPath(pts, {
              roughness: 0.65,
              stroke: "#3f3f46",
              strokeWidth: 1.5,
              strokeLineDash: dashed ? [6, 4] : undefined,
              seed,
            }),
          );

          // Ponta de seta estilo caneta aberta orientada pelo último segmento
          if (pts.length >= 2) {
            const p1 = pts[pts.length - 2];
            const p2 = pts[pts.length - 1];
            const ang = Math.atan2(p2[1] - p1[1], p2[0] - p1[0]);
            const headLen = 8.5;
            const a1 = ang - Math.PI / 6.5;
            const a2 = ang + Math.PI / 6.5;
            const hx1 = p2[0] - headLen * Math.cos(a1);
            const hy1 = p2[1] - headLen * Math.sin(a1);
            const hx2 = p2[0] - headLen * Math.cos(a2);
            const hy2 = p2[1] - headLen * Math.sin(a2);
            gEdges.appendChild(
              svgEl("path", {
                d: `M ${hx1.toFixed(1)} ${hy1.toFixed(1)} L ${p2[0].toFixed(1)} ${p2[1].toFixed(1)} L ${hx2.toFixed(1)} ${hy2.toFixed(1)}`,
                fill: "none",
                stroke: "#3f3f46",
                "stroke-width": 1.65,
                "stroke-linecap": "round",
                "stroke-linejoin": "round",
              }),
            );
          }
        }

        for (const lbl of edge.labels || []) {
          const lx = eox + (lbl.x || 0);
          const ly = eoy + (lbl.y || 0);
          const lw = lbl.width || 44;
          const lh = lbl.height || 18;
          gLabels.appendChild(
            svgEl("rect", {
              x: lx,
              y: ly,
              width: lw,
              height: lh,
              rx: 4,
              fill: "#ffffff",
              stroke: "#d4d4d8",
              "stroke-width": 1,
            }),
          );
          gLabels.appendChild(
            svgEl(
              "text",
              {
                x: lx + lw / 2,
                y: ly + lh / 2 + 4,
                "text-anchor": "middle",
                "font-family": SKETCH_FONT,
                "font-size": 11.5,
                "font-weight": 700,
                fill: "#27272a",
              },
              lbl.text || "",
            ),
          );
        }
      }
      for (const child of node.children || []) {
        walkEdges(child);
      }
    }

    walkEdges(layout);

    svg.appendChild(gContainers);
    svg.appendChild(gNodes);
    svg.appendChild(gEdges);
    svg.appendChild(gLabels);

    mountEl.innerHTML = "";
    mountEl.appendChild(svg);
    mountEl.removeAttribute("data-arch-spec");
  }

  window.renderAllArchV2 = async function () {
    const elk = new ELK();
    const mounts = Array.from(
      document.querySelectorAll(".ds-elk-mount[data-arch-spec]"),
    );
    for (const m of mounts) {
      await renderDiagram(m, elk);
    }
    return mounts.length;
  };
})();
