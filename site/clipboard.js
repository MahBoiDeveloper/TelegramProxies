const copyStatus = document.querySelector(".copy-status");
let statusTimeout;

function showCopyStatus(message) {
  clearTimeout(statusTimeout);
  copyStatus.textContent = message;
  statusTimeout = setTimeout(() => {
    copyStatus.textContent = "";
  }, 3500);
}

document.querySelector("tbody").addEventListener("click", async (event) => {
  if (event.button !== 0 || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) {
    return;
  }

  const link = event.target.closest(".proxy-link");
  const qr = event.target.closest(".qr-frame");
  if (!link && !qr) {
    return;
  }

  event.preventDefault();
  try {
    if (link) {
      await navigator.clipboard.writeText(link.getAttribute("href"));
      showCopyStatus("Ссылка скопирована");
      return;
    }

    if (!navigator.clipboard?.write || !window.ClipboardItem) {
      throw new Error("Image clipboard is unavailable");
    }

    // Start the clipboard write inside the tap gesture, including on Safari.
    const png = fetch(qr.querySelector("img").src).then((response) => {
      if (!response.ok) {
        throw new Error("QR image could not be loaded");
      }
      return response.blob();
    });
    await navigator.clipboard.write([new ClipboardItem({ "image/png": png })]);
    showCopyStatus("QR-код скопирован");
  } catch {
    showCopyStatus(link
      ? "Не удалось скопировать. Используйте меню ссылки."
      : "Не удалось скопировать QR-код. Попробуйте меню изображения.");
  }
});
