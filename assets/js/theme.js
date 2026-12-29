(() => {
  try {
    const saved = localStorage.getItem("gp-theme");
    const preferred = matchMedia("(prefers-color-scheme: light)").matches ? "light" : "dark";
    const theme = saved === "light" || saved === "dark" ? saved : preferred;
    document.documentElement.dataset.theme = theme;
    const meta = document.querySelector('meta[name="theme-color"]');
    if (meta) meta.content = theme === "light" ? "#F7F7FC" : "#080810";
  } catch {
    document.documentElement.dataset.theme = "dark";
  }
})();
