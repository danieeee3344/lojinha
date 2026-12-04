(() => {
    if (!window.gsap || window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
        return;
    }

    const hoverMedia = window.matchMedia("(hover: hover) and (pointer: fine)");
    if (!hoverMedia.matches) {
        return;
    }

    document.querySelectorAll(".product-card").forEach((card) => {
        const image = card.querySelector(".product-image");
        const action = card.querySelector(".product-hover-action");
        if (!image || !action) {
            return;
        }

        const enter = () => {
            window.gsap.to(image, {
                scale: 1.055,
                duration: 0.65,
                ease: "power3.out",
                overwrite: true,
            });
            window.gsap.to(action, {
                autoAlpha: 1,
                y: 0,
                duration: 0.28,
                ease: "power2.out",
                overwrite: true,
            });
        };

        const leave = () => {
            window.gsap.to(image, {
                scale: 1,
                duration: 0.5,
                ease: "power2.out",
                overwrite: true,
            });
            window.gsap.to(action, {
                autoAlpha: 0,
                y: 10,
                duration: 0.2,
                ease: "power2.in",
                overwrite: true,
            });
        };

        card.addEventListener("mouseenter", enter);
        card.addEventListener("mouseleave", leave);
        card.addEventListener("focusin", enter);
        card.addEventListener("focusout", (event) => {
            if (!card.contains(event.relatedTarget)) {
                leave();
            }
        });
    });
})();
