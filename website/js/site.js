(() => {
  const root = document.documentElement;
  const languageButton = document.querySelector("[data-language-toggle]");
  const themeButton = document.querySelector("[data-theme-toggle]");
  const darkPreference = window.matchMedia("(prefers-color-scheme: dark)");
  let language = "es";

  const currentTheme = () => root.dataset.theme === "system"
    ? (darkPreference.matches ? "dark" : "light")
    : root.dataset.theme;

  const translate = () => {
    root.lang = language;
    document.querySelectorAll("[data-es][data-en]").forEach((element) => {
      if (element.hasAttribute("data-html-translation")) {
        element.innerHTML = element.dataset[language];
      } else {
        element.textContent = element.dataset[language];
      }
    });
    document.querySelectorAll("[data-alt-es][data-alt-en]").forEach((element) => {
      element.alt = element.dataset[`alt${language === "es" ? "Es" : "En"}`];
    });
    document.querySelectorAll("[data-aria-es][data-aria-en]").forEach((element) => {
      element.setAttribute("aria-label", element.dataset[`aria${language === "es" ? "Es" : "En"}`]);
    });
    if (languageButton) {
      languageButton.textContent = language === "es" ? "EN" : "ES";
      languageButton.setAttribute("aria-label", language === "es" ? "Switch to English" : "Cambiar a español");
    }
  };

  const syncTheme = () => {
    const dark = currentTheme() === "dark";
    root.dataset.resolvedTheme = dark ? "dark" : "light";
    root.style.colorScheme = dark ? "dark" : "light";
    document.querySelector('meta[name="theme-color"]')?.setAttribute("content", dark ? "#101210" : "#f1f0ea");
    themeButton?.setAttribute("aria-label", dark ? "Cambiar a modo claro" : "Cambiar a modo oscuro");
    themeButton?.setAttribute("aria-pressed", String(dark));
  };

  languageButton?.addEventListener("click", () => {
    language = language === "es" ? "en" : "es";
    translate();
  });

  themeButton?.addEventListener("click", () => {
    root.dataset.theme = currentTheme() === "dark" ? "light" : "dark";
    try {
      sessionStorage.setItem("rendifly-site-theme", root.dataset.theme);
    } catch (error) {
      console.warn("Could not save the selected website theme for this tab.", error);
    }
    syncTheme();
  });

  try {
    const savedTheme = sessionStorage.getItem("rendifly-site-theme");
    if (savedTheme === "light" || savedTheme === "dark") root.dataset.theme = savedTheme;
  } catch (error) {
    console.warn("Could not read the website theme saved for this tab.", error);
  }
  darkPreference.addEventListener?.("change", syncTheme);
  syncTheme();

  const releaseTabs = [...document.querySelectorAll("[data-release-tab]")];
  const selectRelease = (tab) => {
      const selectedRelease = tab.dataset.releaseTab;
      releaseTabs.forEach((item) => {
        const selected = item === tab;
        item.setAttribute("aria-selected", String(selected));
        item.tabIndex = selected ? 0 : -1;
      });
      document.querySelectorAll("[data-release-panel]").forEach((panel) => {
        panel.hidden = panel.dataset.releasePanel !== selectedRelease;
      });
  };
  releaseTabs.forEach((tab) => {
    tab.addEventListener("click", () => selectRelease(tab));
    tab.addEventListener("keydown", (event) => {
      const currentIndex = releaseTabs.indexOf(tab);
      let nextIndex;
      if (event.key === "ArrowRight") nextIndex = (currentIndex + 1) % releaseTabs.length;
      if (event.key === "ArrowLeft") nextIndex = (currentIndex - 1 + releaseTabs.length) % releaseTabs.length;
      if (event.key === "Home") nextIndex = 0;
      if (event.key === "End") nextIndex = releaseTabs.length - 1;
      if (nextIndex === undefined) return;
      event.preventDefault();
      const nextTab = releaseTabs[nextIndex];
      nextTab.focus();
      selectRelease(nextTab);
    });
  });

  const autoplayVideos = [...document.querySelectorAll("video[autoplay][muted][loop]")];
  const videoFallback = (video) => video.parentElement?.querySelector("[data-video-fallback]");
  const showVideoFallback = (video) => {
    const fallback = videoFallback(video);
    if (fallback) fallback.hidden = false;
  };
  autoplayVideos.forEach((video) => {
    const fallback = videoFallback(video);
    if (fallback) fallback.hidden = false;
    video.addEventListener("playing", () => {
      if (fallback) fallback.hidden = true;
    });
    ["loadstart", "waiting", "stalled", "error", "emptied"].forEach((eventName) => {
      video.addEventListener(eventName, () => {
        if (fallback) fallback.hidden = false;
        if (eventName === "error") console.error("Rendifly video failed to load; showing its screenshot fallback.", video.error);
      });
    });
    if (fallback && !video.paused && video.readyState >= 3) fallback.hidden = true;
  });
  const startVideo = (video) => {
    if (video.paused || video.readyState < 3) showVideoFallback(video);
    video.play().catch((error) => {
      if (error.name !== "NotAllowedError" && error.name !== "AbortError") {
        showVideoFallback(video);
        console.error("Rendifly video playback failed.", error);
      }
    });
  };
  if ("IntersectionObserver" in window) {
    const videoObserver = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) startVideo(entry.target);
        else entry.target.pause();
      });
    }, { rootMargin: "120px 0px", threshold: 0 });
    autoplayVideos.forEach((video) => videoObserver.observe(video));
  } else {
    autoplayVideos.forEach(startVideo);
  }

  const revealTargets = document.querySelectorAll(
    ".section-heading, .experience-shot, .photo-card-feature, .photo-notice, .demo-card, .audience-card, .value-row, .local-copy, .community-copy, .local-flow, .release-panel"
  );
  const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  if ("IntersectionObserver" in window && !reducedMotion) {
    const revealObserver = new IntersectionObserver((entries, observer) => {
      entries.forEach((entry) => {
        if (!entry.isIntersecting) return;
        entry.target.classList.add("is-visible");
        observer.unobserve(entry.target);
      });
    }, { rootMargin: "0px 0px -24px 0px", threshold: 0.12 });
    revealTargets.forEach((element) => {
      element.classList.add("reveal-on-scroll");
      revealObserver.observe(element);
    });
  } else {
    revealTargets.forEach((element) => element.classList.add("is-visible"));
  }
})();
