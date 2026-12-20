"use strict";

const zh = document.documentElement.lang === "zh-Hant";
const toast = document.querySelector("#toast");
let timer;
function announce(message) {
  toast.textContent = message;
  clearTimeout(timer);
  timer = setTimeout(() => { toast.textContent = ""; }, 2600);
}

for (const button of document.querySelectorAll(".copy-btn")) {
  button.hidden = false;
  button.addEventListener("click", async () => {
    const code = button.previousElementSibling;
    try {
      await navigator.clipboard.writeText(code.textContent);
      button.classList.add("done");
      setTimeout(() => button.classList.remove("done"), 2000);
      announce(zh ? "已複製指令" : "Command copied");
    } catch {
      const selection = window.getSelection();
      selection.selectAllChildren(code);
      announce(zh ? "已選取指令，請手動複製" : "Command selected. Copy it manually.");
    }
  });
}

const input = document.querySelector(".search-box input");
if (input) {
  const tabs = [...document.querySelectorAll("[data-filter]")];
  const rows = [...document.querySelectorAll("[data-kind]")].map(row => ({
    row, text: [row.dataset.slug, row.querySelector(".summary").textContent].join(" ").toLowerCase(),
  }));
  const refresh = () => {
    const kind = tabs.find(tab => tab.getAttribute("aria-pressed") === "true")?.dataset.filter || "all";
    const query = input.value.trim().toLowerCase();
    let count = 0;
    for (const { row, text } of rows) {
      row.hidden = (kind !== "all" && kind !== row.dataset.kind) || !text.includes(query);
      if (!row.hidden) count++;
    }
    document.querySelector("#count").textContent = count;
    document.querySelector(".empty").hidden = count > 0;
  };

  input.parentElement.hidden = !rows.length;
  input.addEventListener("input", refresh);
  for (const tab of tabs) {
    tab.parentElement.hidden = false;
    tab.addEventListener("click", () => {
      for (const button of tabs) button.setAttribute("aria-pressed", String(button === tab));
      refresh();
    });
  }
  window.addEventListener("pageshow", refresh);
}
