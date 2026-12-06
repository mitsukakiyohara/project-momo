/* Dash Cytoscape 1.0.2 exposes its graph instance as window.cy. */
window.momoGraph = {
    domain: undefined,
    reset: null,
    pending: null,
    positions: new Map(),

    update(model, domain, selected, range, reset, edits) {
        domain = domain || null;
        const render = () => {
            const cy = window.cy;
            if (!cy || !cy.container()) {
                this.pending = setTimeout(render, 50);
                return;
            }

            const definitions = domain ? model.domains[domain] : model.overview;
            const matches = (node) => !range || node.data.dates.some(
                (date) => range[0] <= date && date <= range[1]
            );
            const notes = document.getElementById("empty-map");
            if (notes) {
                notes.hidden = !domain || definitions.some(
                    (node) => node.data.kind === "stage" && matches(node)
                );
            }
            const changedDomain = this.domain !== domain;
            bindDomainTooltip(cy);
            if (changedDomain) hideDomainTooltip();
            const resetView = this.reset !== reset && reset != null;
            this.domain = domain;
            this.reset = reset;

            const wanted = new Set(definitions.filter((item) =>
                item.data.kind === "stage" && matches(item)
            ).map((item) => item.data.id));

            cy.batch(() => {
                if (changedDomain) {
                    cy.nodes().forEach((node) => this.positions.set(node.id(), {...node.position()}));
                    cy.elements().remove();
                }
                if (resetView) {
                    definitions.forEach((item) => this.positions.delete(item.data.id));
                }

                for (const item of definitions) {
                    const data = item.data;
                    const id = data.id;
                    const filtered = domain && (data.kind === "stage" || data.target);
                    const show = !filtered || wanted.has(data.target || id);
                    let element = cy.getElementById(id);
                    if (!show) {
                        if (element.length && !element.hasClass("outside")) {
                            element.addClass("outside");
                            setTimeout(() => {
                                if (!element.removed() && element.hasClass("outside")) {
                                    if (element.isNode()) {
                                        this.positions.set(id, {...element.position()});
                                    }
                                    element.remove();
                                }
                            }, reducedMotion.matches ? 0 : fadeDuration);
                        }
                        continue;
                    }
                    if (!element.length) {
                        element = cy.add({
                            ...item,
                            data: {...data},
                            position: item.position && {...(this.positions.get(id) || item.position)},
                        });
                        if (!changedDomain && !reducedMotion.matches) {
                            element.addClass("outside");
                            requestAnimationFrame(() => element.removeClass("outside"));
                        }
                    } else {
                        element.removeClass("outside");
                    }
                    if (resetView && element.isNode()) element.position(item.position);
                    if (data.kind === "domain") {
                        const count = model.domains[data.topic].filter(
                            (stage) => stage.data.kind === "stage" && matches(stage)
                        ).length;
                        element.toggleClass("dim", count === 0);
                        // Circle area is proportional for positive counts; zero uses a small marker.
                        element.data({count, diameter: count ? 26 * Math.sqrt(count) : 18});
                        if (hoveredDomain === id) showDomainTooltip(element);
                    }
                    if (data.kind === "stage") {
                        const changed = Object.hasOwn(edits, id);
                        element.toggleClass("active", id === selected);
                        element.toggleClass("edited", changed);
                        element.data("label", changed ? revisedLabel(edits[id]) : data.label);
                    }
                }
            });
            // Domain edges are added after their nodes, so set their emphasis after the batch.
            if (!domain) {
                cy.edges().forEach((line) => line.toggleClass("dim", line.target().hasClass("dim")));
            }
            if (changedDomain || resetView) {
                cy.resize();
                // Fit the complete radius even if only one stage is visible.
                const radius = domain ? 244 : 223;
                const zoom = Math.min(cy.width(), cy.height()) / (radius * 2);
                cy.viewport({zoom, pan: {x: cy.width() / 2, y: cy.height() / 2}});
            }
        };
        clearTimeout(this.pending);
        render();
    },
};

const reducedMotion = matchMedia("(prefers-reduced-motion: reduce)");
const fadeDuration = 160;
const filler = new Set("a an and are as at be been but by for from had has have i in is it me my of on or our so that the their them there they this to was we were when with you your yours".split(" "));

function revisedLabel(text) {
    const words = text.match(/[\p{L}\p{N}]+(?:['’.-][\p{L}\p{N}]+)*/gu) || [];
    const meaningful = words.filter((word) => !filler.has(word.toLowerCase()));
    const chosen = meaningful.length >= 2 ? meaningful.slice(0, 3) : words.slice(0, 2);
    if (chosen.length === 1) chosen.push("Stage");
    return chosen.map((word) => word[0].toUpperCase() + word.slice(1)).join(" ") || "Edited Stage";
}

let hoveredDomain = null;

function hideDomainTooltip() {
    hoveredDomain = null;
    document.getElementById("domain-tooltip").hidden = true;
}

function showDomainTooltip(node) {
    const tip = document.getElementById("domain-tooltip");
    const count = node.data("count");
    tip.textContent = `${node.data("topic")} · ${count} memory ${count === 1 ? "stage" : "stages"}`;
    const origin = node.cy().container().getBoundingClientRect();
    const point = node.renderedPosition();
    tip.hidden = false;
    tip.style.left = `${Math.max(6, Math.min(innerWidth - tip.offsetWidth - 6,
        origin.left + point.x - tip.offsetWidth / 2))}px`;
    tip.style.top = `${Math.max(6, origin.top + point.y - node.renderedHeight() / 2 - tip.offsetHeight - 6)}px`;
}

function bindDomainTooltip(cy) {
    if (cy.scratch("_domainTooltip")) return;
    cy.scratch("_domainTooltip", true);
    cy.on("mouseover", ".domain", ({target}) => {
        hoveredDomain = target.id();
        showDomainTooltip(target);
    });
    cy.on("mouseout", ".domain", hideDomainTooltip);
    cy.on("pan zoom resize grab", hideDomainTooltip);
}
