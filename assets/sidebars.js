/* Layout controls stay in the browser and do not trigger Dash callbacks. */
(() => {
    const narrow = matchMedia("(max-width: 820px)");
    const collapsedWidth = 42;
    const centerMinimum = 335;
    const clamp = (value, min, max) => Math.min(max, Math.max(min, value));

    function attach() {
        const dashboard = document.getElementById("dashboard");
        const map = document.getElementById("map");
        if (!dashboard || !map) return;
        observer.disconnect();

        const panels = ["left", "right"].map((side) => {
            const panel = document.getElementById(`${side}-sidebar`);
            return {
                side, panel,
                content: document.getElementById(`${side}-sidebar-content`),
                button: document.getElementById(`${side}-sidebar-toggle`),
                divider: document.getElementById(`${side}-sidebar-divider`),
                min: Number(panel.dataset.min), max: Number(panel.dataset.max),
                preferred: Number(panel.dataset.width), collapsed: false,
            };
        });
        const budget = () => dashboard.clientWidth - centerMinimum;

        function layout() {
            const minimums = panels.map((p) => p.collapsed ? collapsedWidth : p.min);
            const ideals = panels.map((p) => p.collapsed ? collapsedWidth : p.preferred);
            const slack = ideals.reduce((sum, width, i) => sum + width - minimums[i], 0);
            const available = budget() - minimums[0] - minimums[1];
            const ratio = slack ? clamp(available / slack, 0, 1) : 1;
            const widths = ideals.map((width, i) => Math.floor(minimums[i] + (width - minimums[i]) * ratio));
            panels.forEach((p, i) => {
                dashboard.style.setProperty(`--${p.side}-width`, `${widths[i]}px`);
                p.divider.setAttribute("aria-valuenow", widths[i]);
                p.divider.setAttribute("aria-valuemax",
                    Math.max(p.min, Math.min(p.max, budget() - widths[1 - i])));
            });
        }

        panels.forEach((p, i) => {
            const other = panels[1 - i];
            const direction = p.side === "left" ? 1 : -1;
            const width = () => p.panel.offsetWidth;
            const limit = () => Math.max(p.min, Math.min(p.max, budget() - other.panel.offsetWidth));
            const resize = (requested) => {
                // Freeze the other sidebar's displayed width if it was constrained by the viewport.
                const target = clamp(requested, p.min, limit());
                dashboard.style.setProperty(`--${p.side}-width`, `${target}px`);
                p.preferred = target;
                p.divider.setAttribute("aria-valuenow", target);
                other.divider.setAttribute("aria-valuemax",
                    Math.max(other.min, Math.min(other.max, budget() - target)));
            };

            p.button.addEventListener("click", () => {
                p.collapsed = !p.collapsed;
                p.panel.classList.toggle("is-collapsed", p.collapsed);
                p.content.hidden = p.collapsed;
                const label = p.button.firstElementChild.textContent;
                p.button.setAttribute("aria-expanded", String(!p.collapsed));
                p.button.setAttribute("aria-label", `${p.collapsed ? "Expand" : "Collapse"} ${label}`);
                p.button.lastElementChild.textContent = p.collapsed ? "+" : "−";
                layout();
            });
            let drag = null;
            p.divider.addEventListener("pointerdown", (event) => {
                if (event.button !== 0 || drag || p.collapsed || narrow.matches) return;
                event.preventDefault();
                p.divider.focus();
                p.divider.setPointerCapture(event.pointerId);
                drag = {pointer: event.pointerId, start: event.clientX, width: width()};
                dashboard.classList.add("is-resizing");
            });
            p.divider.addEventListener("pointermove", (event) => {
                if (drag?.pointer === event.pointerId) {
                    resize(drag.width + direction * (event.clientX - drag.start));
                }
            });
            p.divider.addEventListener("lostpointercapture", (event) => {
                if (drag?.pointer !== event.pointerId) return;
                drag = null;
                dashboard.classList.remove("is-resizing");
            });
            p.divider.addEventListener("keydown", (event) => {
                const targets = {
                    ArrowLeft: width() - direction * 16,
                    ArrowRight: width() + direction * 16,
                    Home: p.min, End: limit(),
                };
                if (!Object.hasOwn(targets, event.key)) return;
                event.preventDefault();
                resize(targets[event.key]);
            });
            p.button.setAttribute("aria-label", `Collapse ${p.button.firstElementChild.textContent}`);
        });

        new ResizeObserver(layout).observe(dashboard);
        layout();

        // Repaint Cytoscape around the same model point and keep the user's relative zoom.
        // The DOM-based frequency strip already observes its own width in timeline.js.
        let previous = null;
        new ResizeObserver(([entry]) => {
            const {width, height} = entry.contentRect;
            const cy = window.cy;
            if (!cy || !width || !height) return;
            const size = {width, height};
            if (previous && width !== previous.width) {
                const pan = cy.pan();
                const oldZoom = cy.zoom();
                // Fit changes in horizontal space without rescaling for unrelated content-height changes.
                const ratio = Math.min(width, previous.height) / Math.min(previous.width, previous.height);
                cy.resize();
                const zoom = clamp(ratio * oldZoom, cy.minZoom(), cy.maxZoom());
                const scale = zoom / oldZoom;
                cy.viewport({
                    zoom,
                    pan: {
                        x: width / 2 + (pan.x - previous.width / 2) * scale,
                        y: height / 2 + (pan.y - previous.height / 2) * scale,
                    },
                });
            } else {
                cy.resize();
            }
            previous = size;
        }).observe(map);
    }

    const observer = new MutationObserver(attach);
    observer.observe(document.documentElement, {childList: true, subtree: true});
    attach();
})();
