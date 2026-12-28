// Shows that something is happening after you press a button: it gets a spinner until the next page is
// here. On the free server that can take a while.
addEventListener("submit", (event) => {
  event.submitter?.setAttribute("aria-busy", "true");
});

// The browser may keep this page and bring it back when you go back, still spinning.
addEventListener("pageshow", () => {
  document.querySelector("button[aria-busy]")?.removeAttribute("aria-busy");
});
