(function () {
  var THEME_KEY = "bio-theme";
  var ACCENT_KEY = "bio-accent";
  var THEMES = ["teal", "paper", "slate", "clay"];

  function readStore(key) {
    try {
      return localStorage.getItem(key);
    } catch (err) {
      return null;
    }
  }

  function writeStore(key, value) {
    try {
      if (value) {
        localStorage.setItem(key, value);
      } else {
        localStorage.removeItem(key);
      }
    } catch (err) {
      return;
    }
  }

  function normalizeTheme(value) {
    return THEMES.indexOf(value) === -1 ? "teal" : value;
  }

  function hexToRgb(hex) {
    var value = String(hex || "").replace("#", "");
    if (value.length !== 6) {
      return null;
    }
    return {
      r: parseInt(value.slice(0, 2), 16),
      g: parseInt(value.slice(2, 4), 16),
      b: parseInt(value.slice(4, 6), 16),
    };
  }

  function channel(value) {
    var scaled = value / 255;
    return scaled <= 0.03928 ? scaled / 12.92 : Math.pow((scaled + 0.055) / 1.055, 2.4);
  }

  function luminance(rgb) {
    return 0.2126 * channel(rgb.r) + 0.7152 * channel(rgb.g) + 0.0722 * channel(rgb.b);
  }

  function mix(rgb, target, amount) {
    return {
      r: Math.round(rgb.r + (target - rgb.r) * amount),
      g: Math.round(rgb.g + (target - rgb.g) * amount),
      b: Math.round(rgb.b + (target - rgb.b) * amount),
    };
  }

  function toHex(rgb) {
    function part(value) {
      var text = value.toString(16);
      return text.length === 1 ? "0" + text : text;
    }
    return "#" + part(rgb.r) + part(rgb.g) + part(rgb.b);
  }

  function clearAccentOverrides() {
    var root = document.documentElement;
    root.style.removeProperty("--accent");
    root.style.removeProperty("--accent-dark");
    root.style.removeProperty("--accent-soft");
    root.style.removeProperty("--on-accent");
    root.style.removeProperty("--hero-to");
  }

  function applyAccent(hex) {
    var rgb = hexToRgb(hex);
    if (!rgb) {
      clearAccentOverrides();
      return;
    }
    var root = document.documentElement;
    var dark = luminance(rgb) > 0.45;
    root.style.setProperty("--accent", hex);
    root.style.setProperty("--accent-dark", toHex(mix(rgb, 0, 0.22)));
    root.style.setProperty("--accent-soft", toHex(mix(rgb, 255, 0.82)));
    root.style.setProperty("--on-accent", dark ? "#1b2a2f" : "#ffffff");
    root.style.setProperty("--hero-to", hex);
  }

  function applyTheme(theme, accent) {
    var chosen = normalizeTheme(theme);
    document.documentElement.setAttribute("data-theme", chosen);
    if (accent) {
      applyAccent(accent);
    } else {
      clearAccentOverrides();
    }
    writeStore(THEME_KEY, chosen);
    if (accent) {
      writeStore(ACCENT_KEY, accent);
    } else {
      writeStore(ACCENT_KEY, "");
    }
    syncControls(chosen, accent);
  }

  function syncControls(theme, accent) {
    var buttons = document.querySelectorAll("[data-theme-choice]");
    for (var i = 0; i < buttons.length; i += 1) {
      var active = buttons[i].getAttribute("data-theme-choice") === theme;
      buttons[i].classList.toggle("is-active", active);
      buttons[i].setAttribute("aria-pressed", active ? "true" : "false");
    }
    var picker = document.getElementById("theme-accent");
    if (picker) {
      picker.value = accent || getComputedStyle(document.documentElement).getPropertyValue("--accent").trim() || "#0f766e";
    }
  }

  var savedTheme = normalizeTheme(readStore(THEME_KEY));
  var savedAccent = readStore(ACCENT_KEY);
  applyTheme(savedTheme, savedAccent);

  document.addEventListener("DOMContentLoaded", function () {
    applyTheme(normalizeTheme(readStore(THEME_KEY)), readStore(ACCENT_KEY));

    var buttons = document.querySelectorAll("[data-theme-choice]");
    for (var i = 0; i < buttons.length; i += 1) {
      buttons[i].addEventListener("click", function (event) {
        applyTheme(event.currentTarget.getAttribute("data-theme-choice"), readStore(ACCENT_KEY));
      });
    }

    var picker = document.getElementById("theme-accent");
    if (picker) {
      picker.addEventListener("input", function (event) {
        applyTheme(normalizeTheme(readStore(THEME_KEY)), event.currentTarget.value);
      });
    }

    var reset = document.getElementById("theme-accent-reset");
    if (reset) {
      reset.addEventListener("click", function () {
        applyTheme(normalizeTheme(readStore(THEME_KEY)), "");
      });
    }
  });
})();
