// Progressive category filter for business directory pages; all links work without it.
(() => {
  const input = document.querySelector(".biz-filter");
  const none = document.querySelector(".biz-none");
  if (!input) return;
  input.hidden = false;
  input.addEventListener("input", () => {
    const q = input.value.trim().toLowerCase();
    let shown = 0;
    document.querySelectorAll(".biz-cols .biz-grp").forEach((group) => {
      let visible = 0;
      group.querySelectorAll(".biz-cl").forEach((link) => {
        const hit = !q || link.dataset.name.includes(q);
        link.hidden = !hit;
        visible += hit;
      });
      group.hidden = !visible;
      shown += visible;
    });
    if (none) none.hidden = shown > 0;
  });
})();
