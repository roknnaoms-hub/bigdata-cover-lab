const button = document.getElementById("copy");
const commands = document.getElementById("commands");
const status = document.getElementById("status");
if (navigator.clipboard && window.isSecureContext) {
  button.hidden = false;
  button.addEventListener("click", async () => {
    try {
      await navigator.clipboard.writeText(commands.textContent);
      button.textContent = status.textContent = "복사 완료";
    } catch {
      const range = document.createRange();
      range.selectNodeContents(commands);
      const selection = window.getSelection();
      selection.removeAllRanges();
      selection.addRange(range);
      button.textContent = status.textContent = "선택한 명령을 복사하세요";
    }
  });
}
