const heritageScene = document.querySelector(".landing-scene");

if (heritageScene && window.gsap && window.ScrollTrigger) {
  const { gsap, ScrollTrigger } = window;
  const stage = heritageScene.querySelector(".heritage-stage");
  const portal = heritageScene.querySelector(".heritage-portal");
  const opening = heritageScene.querySelector(".heritage-opening");
  const openingDistance = () => heritageScene.offsetHeight - 2 * stage.offsetHeight;
  gsap.registerPlugin(ScrollTrigger);
  ScrollTrigger.config({ ignoreMobileResize: true });

  const motion = gsap.matchMedia();
  motion.add("(prefers-reduced-motion: no-preference) and (min-height: 500px)", () => {
    heritageScene.classList.add("has-heritage-motion");

    function measureArch() {
      const styles = getComputedStyle(portal);
      const { clientWidth: width, clientHeight: height } = stage;

      return {
        edge: parseFloat(styles.getPropertyValue("--arch-edge")),
        start: {
          width: parseFloat(styles.width),
          height: parseFloat(styles.height),
          top: parseFloat(styles.top),
        },
        // Overshoot the viewport so the arch's curved shoulders also clear its corners.
        end: { width: width * 1.29, height: height * 1.88, top: height * -.8 },
      };
    }

    let arch = measureArch();
    const archTiming = { duration: .94, ease: "power1.out" };
    const vineTravel = () => stage.clientWidth * .5 + 80;
    const vineTiming = { yPercent: -35, duration: .52, ease: "power1.out" };
    const maskSize = ({ width, height }) => `${width - 2 * arch.edge}px ${height - 2 * arch.edge}px`;
    const maskPosition = ({ top }) => `50% ${top + arch.edge}px`;

    // The extra stage height keeps the photo pinned while the opaque catalogue passes over it.
    const journey = gsap.timeline({
      defaults: { ease: "none" },
      scrollTrigger: {
        trigger: heritageScene,
        start: "top top",
        end: () => `+=${openingDistance()}`,
        scrub: true,
        invalidateOnRefresh: true,
        onRefreshInit: () => { arch = measureArch(); },
      },
    });

    // The aperture grows faster than the camera push so the temple gains depth without losing its surroundings.
    journey
      .fromTo(opening, {
        maskSize: () => maskSize(arch.start),
        maskPosition: () => maskPosition(arch.start),
      }, {
        ...archTiming,
        maskSize: () => maskSize(arch.end),
        maskPosition: () => maskPosition(arch.end),
      }, .06)
      .to(portal, {
        ...archTiming,
        y: () => arch.end.top - arch.start.top,
        scaleX: () => arch.end.width / arch.start.width,
        scaleY: () => arch.end.height / arch.start.height,
      }, .06)
      .to(".heritage-image", {
        scale: 1.27, xPercent: 3.4, yPercent: -2.25, duration: .92, ease: "power2.out",
      }, .08)
      .to(".hero-paper", { x: -18, y: -51, scale: 1.055, duration: 1, ease: "none" }, 0)
      .to(".heritage-wheel-left", { rotation: 64, xPercent: -22, yPercent: 12, duration: .82 }, 0)
      .to(".heritage-wheel-right", { rotation: -48, xPercent: 21, yPercent: -13, duration: .82 }, 0)
      .to(".heritage-rangoli-left", { rotation: -45, xPercent: -28, yPercent: -33, duration: .74 }, 0)
      .to(".heritage-ornaments .heritage-mandala", { rotation: 32, yPercent: 24, duration: .74 }, 0)
      .to(".hero-vine-left, .hero-vine-crown-left", { ...vineTiming, x: () => -vineTravel(), rotation: -18 }, 0)
      .to(".hero-vine-right, .hero-vine-crown-right", { ...vineTiming, x: vineTravel, rotation: 18 }, 0)
      .to(".hero-floral-seal", { yPercent: -320, rotation: 32, duration: .52, ease: "power1.out" }, 0)
      .to(".hero-vines", { opacity: 0, duration: .15 }, .37)
      .to(".heritage-bell-left", { rotation: -16, yPercent: -28, duration: .66 }, 0)
      .to(".heritage-bell-right", { rotation: 12, yPercent: -35, duration: .66 }, 0)
      .to(".heritage-peacock", { yPercent: 28, duration: .7 }, 0)
      .to(".hero-control", { autoAlpha: 0, y: -10, duration: .25 }, .41)
      .to(".heritage-ornaments", { opacity: 0, duration: .26 }, .54);

    gsap.to(".heritage-image", {
      filter: "blur(11px)",
      ease: "power1.inOut",
      scrollTrigger: {
        trigger: heritageScene,
        start: () => openingDistance() * .46,
        end: () => openingDistance() + stage.offsetHeight * .42,
        scrub: true,
      },
    });

    gsap.fromTo(".catalogue-paper-drift", { y: 38 }, {
      y: -37, ease: "none",
      scrollTrigger: { trigger: ".scheme-finder", start: "top bottom", end: "bottom top", scrub: true },
    });
    gsap.fromTo(".catalogue-warli", { xPercent: 9, yPercent: 27, rotation: -14 }, {
      xPercent: -8, yPercent: -27, rotation: 22, ease: "none",
      scrollTrigger: { trigger: ".scheme-finder", start: "top bottom", end: "bottom top", scrub: true },
    });
    gsap.fromTo(".catalogue-kolam, .catalogue-paisley", { xPercent: -10, yPercent: -24, rotation: 14 }, {
      xPercent: 9, yPercent: 33, rotation: -23, ease: "none",
      scrollTrigger: { trigger: ".scheme-results", start: "top bottom", end: "bottom top", scrub: true },
    });
    gsap.fromTo(".catalogue-vine-left, .catalogue-vine-upper", { yPercent: 18 }, {
      yPercent: -20, ease: "none",
      scrollTrigger: { trigger: ".scheme-finder", start: "top bottom", end: "bottom top", scrub: true },
    });
    gsap.fromTo(".catalogue-vine-right, .catalogue-vine-lower, .catalogue-rosette, .catalogue-lotus", { yPercent: -20 }, {
      yPercent: 26, ease: "none",
      scrollTrigger: { trigger: ".scheme-results", start: "top bottom", end: "bottom top", scrub: true },
    });
    gsap.fromTo(".heritage-note-image img", { yPercent: -5, scale: 1.14 }, {
      yPercent: 5, scale: 1.14, ease: "none",
      scrollTrigger: { trigger: ".heritage-note", start: "top bottom", end: "bottom top", scrub: true },
    });
    gsap.fromTo(".heritage-note > .heritage-mandala", { yPercent: 18, rotation: 9 }, {
      yPercent: -18, rotation: -16, ease: "none",
      scrollTrigger: { trigger: ".heritage-note", start: "top bottom", end: "bottom top", scrub: true },
    });
    gsap.fromTo(".note-paper", { y: -38 }, {
      y: 39, ease: "none",
      scrollTrigger: { trigger: ".heritage-note", start: "top bottom", end: "bottom top", scrub: true },
    });

    return () => heritageScene.classList.remove("has-heritage-motion");
  });
}
