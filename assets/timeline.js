/* The physical timeline viewport represents up to 60 sampled calendar days. */
(() => {
    const dayMs = 86_400_000;
    const attach = () => {
        const scroll = document.getElementById("timeline-scroll");
        if (!scroll) return;
        observer.disconnect();
        const track = document.getElementById("timeline-track");
        const label = document.getElementById("window-label");
        const start = Date.parse(scroll.dataset.start);
        const days = Number(scroll.dataset.days);
        const size = Math.min(days, Number(scroll.dataset.window));
        let dayWidth = 0;
        let offset = 0;
        let active = false;
        let frame;
        let previous = "";
        const iso = (day) => new Date(start + day * dayMs).toISOString().slice(0, 10);

        function publish() {
            if (!window.dash_clientside?.set_props) {
                requestAnimationFrame(publish);
                return;
            }
            const selection = active ? [iso(offset), iso(offset + size - 1)] : null;
            const key = JSON.stringify(selection);
            if (key === previous) return;
            previous = key;
            label.textContent = selection ? selection.join(" – ") : "All dates";
            window.dash_clientside.set_props("active-window", {data: selection});
        }

        function navigate(direction) {
            active = true;
            const next = Math.max(0, Math.min(days - size, offset + direction * 14));
            offset = next;
            scroll.scrollLeft = next * dayWidth;
            publish();
        }

        new ResizeObserver(() => {
            if (!scroll.clientWidth) return;
            dayWidth = scroll.clientWidth / size;
            track.style.width = `${days * dayWidth}px`;
            scroll.scrollLeft = offset * dayWidth;
        }).observe(scroll);

        scroll.addEventListener("scroll", () => {
            cancelAnimationFrame(frame);
            frame = requestAnimationFrame(() => {
                if (!dayWidth) return;
                const next = Math.max(0, Math.min(days - size, Math.round(scroll.scrollLeft / dayWidth)));
                if (next === offset) return;
                offset = next;
                active = true;
                publish();
            });
        }, {passive: true});
        scroll.addEventListener("keydown", (event) => {
            if (event.key !== "ArrowLeft" && event.key !== "ArrowRight") return;
            event.preventDefault();
            navigate(event.key === "ArrowLeft" ? -1 : 1);
        });
        document.getElementById("earlier").addEventListener("click", () => navigate(-1));
        document.getElementById("later").addEventListener("click", () => navigate(1));
        document.getElementById("all-dates").addEventListener("click", () => {
            offset = 0;
            active = false;
            scroll.scrollLeft = 0;
            publish();
        });
    };
    const observer = new MutationObserver(attach);
    observer.observe(document.documentElement, {childList: true, subtree: true});
    attach();
})();
