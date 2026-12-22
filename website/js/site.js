(() => {
  const root = document.documentElement;
  const languageButton = document.querySelector("[data-language-toggle]");
  const themeButton = document.querySelector("[data-theme-toggle]");
  const darkPreference = window.matchMedia("(prefers-color-scheme: dark)");
  const consentKey = "rendifly-site-storage-consent";
  const themeKey = "rendifly-site-theme";
  let language = "es";
  let storageConsent = null;

  try {
    const savedConsent = sessionStorage.getItem(consentKey);
    if (savedConsent === "accepted" || savedConsent === "rejected") storageConsent = savedConsent;
  } catch (error) {
    console.warn("Could not read the website storage preference.", error);
  }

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
    if (storageConsent === "accepted") {
      try {
        sessionStorage.setItem(themeKey, root.dataset.theme);
      } catch (error) {
        console.warn("Could not save the selected website theme for this tab.", error);
      }
    }
    syncTheme();
  });

  if (storageConsent === "accepted") {
    try {
      const savedTheme = sessionStorage.getItem(themeKey);
      if (savedTheme === "light" || savedTheme === "dark") root.dataset.theme = savedTheme;
    } catch (error) {
      console.warn("Could not read the website theme saved for this tab.", error);
    }
  }
  darkPreference.addEventListener?.("change", syncTheme);
  syncTheme();

  const consentPanel = document.createElement("aside");
  consentPanel.className = "cookie-consent";
  consentPanel.hidden = true;
  consentPanel.setAttribute("role", "region");
  consentPanel.setAttribute("aria-labelledby", "cookie-consent-title");
  consentPanel.innerHTML = `
    <div class="cookie-consent-copy">
      <strong id="cookie-consent-title" data-es="Cookies y preferencias" data-en="Cookies and preferences">Cookies y preferencias</strong>
      <p data-es="No usamos cookies de publicidad ni analítica. Si aceptas, guardaremos el tema elegido solo durante esta sesión; si no, la web seguirá el tema de tu dispositivo." data-en="We use no advertising or analytics cookies. If you accept, we will save your chosen theme for this session only; otherwise, the site will use your device theme.">No usamos cookies de publicidad ni analítica. Si aceptas, guardaremos el tema elegido solo durante esta sesión; si no, la web seguirá el tema de tu dispositivo.</p>
      <a href="/cookies" data-es="Leer política de cookies" data-en="Read the cookie policy">Leer política de cookies</a>
    </div>
    <div class="cookie-consent-actions">
      <button type="button" class="cookie-consent-reject" data-cookie-reject data-es="Rechazar" data-en="Reject">Rechazar</button>
      <button type="button" class="cookie-consent-accept" data-cookie-accept data-es="Aceptar" data-en="Accept">Aceptar</button>
    </div>`;
  document.body.append(consentPanel);

  const saveConsent = (choice) => {
    storageConsent = choice;
    try {
      sessionStorage.setItem(consentKey, choice);
      if (choice === "accepted") sessionStorage.setItem(themeKey, root.dataset.theme);
      else sessionStorage.removeItem(themeKey);
    } catch (error) {
      console.warn("Could not save the website storage preference.", error);
    }
    if (choice === "rejected") root.dataset.theme = "system";
    syncTheme();
    consentPanel.hidden = true;
  };
  consentPanel.querySelector("[data-cookie-accept]").addEventListener("click", () => saveConsent("accepted"));
  consentPanel.querySelector("[data-cookie-reject]").addEventListener("click", () => saveConsent("rejected"));

  document.querySelectorAll(".footer-cookie-note").forEach((note) => {
    const settingsButton = document.createElement("button");
    settingsButton.type = "button";
    settingsButton.className = "cookie-settings-button";
    settingsButton.dataset.es = "Preferencias";
    settingsButton.dataset.en = "Preferences";
    settingsButton.textContent = language === "es" ? "Preferencias" : "Preferences";
    settingsButton.addEventListener("click", () => {
      consentPanel.hidden = false;
      consentPanel.querySelector("[data-cookie-accept]").focus();
    });
    note.append(settingsButton);
  });

  if (storageConsent === null) consentPanel.hidden = false;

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
