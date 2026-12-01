(function () {
  if (
    window.matchMedia("(prefers-reduced-motion: reduce)").matches ||
    !window.matchMedia("(hover: hover)").matches
  ) {
    return;
  }

  document.querySelectorAll(".product-card").forEach(function (card) {
    card.addEventListener("pointermove", function (event) {
      var rect = card.getBoundingClientRect();
      var x = (event.clientX - rect.left) / rect.width - 0.5;
      var y = (event.clientY - rect.top) / rect.height - 0.5;

      card.style.setProperty("--card-rotate-x", String(-y * 5) + "deg");
      card.style.setProperty("--card-rotate-y", String(x * 5) + "deg");
    });

    card.addEventListener("pointerleave", function () {
      card.style.setProperty("--card-rotate-x", "0deg");
      card.style.setProperty("--card-rotate-y", "0deg");
    });
  });
})();
