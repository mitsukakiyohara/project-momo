/* Dash Cytoscape 1.0.2 exposes its single graph instance as window.cy.
 * Update labels/classes in place so saved edits preserve dragged positions.
 */
window.momoGraph = {
    pending: null,
    lastView: null,

    update(selected, view, edits) {
        const refresh = () => {
            const cy = window.cy;
            if (!cy || !cy.nodes(".stage").length) {
                this.pending = setTimeout(refresh, 50);
                return;
            }
            cy.batch(() => {
                cy.nodes(".stage").forEach((node) => {
                    const id = node.id();
                    if (node.scratch("_originalLabel") === undefined) {
                        node.scratch("_originalLabel", node.data("label"));
                    }
                    const changed = Object.hasOwn(edits, id);
                    const words = changed ? edits[id].trim().split(/\s+/u) : [];
                    const label = changed
                        ? words.slice(0, 6).join(" ") + (words.length > 6 ? "…" : "")
                        : node.scratch("_originalLabel");
                    node.data("label", label);
                    node.toggleClass("edited", changed);
                    node.toggleClass("active", id === selected);
                });
            });
            if (!view || view === this.lastView) return;
            this.lastView = view;
            if (view.action === "reset") {
                cy.batch(() => cy.nodes(".stage").positions((node) => node.data("home")));
                cy.fit(cy.elements(), 24);
            } else {
                const node = cy.getElementById(view.id);
                if (node.length) {
                    cy.zoom(Math.max(cy.zoom(), 0.75));
                    cy.center(node);
                    const pan = cy.pan();
                    // Keep more of the remaining lane in view when opening its early stages.
                    if (node.data("home").x < 288) {
                        cy.pan({x: pan.x - cy.width() / 4, y: pan.y});
                    }
                }
            }
        };
        clearTimeout(this.pending);
        refresh();
    }
};
