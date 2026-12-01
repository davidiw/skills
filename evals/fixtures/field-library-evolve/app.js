const storageKey = "borrow-bench:returned";
const returnedIds = new Set(JSON.parse(localStorage.getItem(storageKey) || "[]"));
const list = document.querySelector("#loans");
const confirmation = document.querySelector("dialog");
let selectedId;

function renderLoans() {
  list.replaceChildren();
  for (const loan of inventory) {
    const row = document.createElement("li");
    const title = document.createElement("strong");
    const details = document.createElement("span");
    const condition = document.createElement("span");
    title.textContent = `${loan.name} · ${loan.id}`;
    details.textContent = `${loan.member} · Due ${loan.due}`;
    condition.textContent = loan.condition;
    row.append(title, details, condition);

    if (returnedIds.has(loan.id)) {
      const status = document.createElement("span");
      status.textContent = "Returned";
      row.append(status);
    } else {
      const action = document.createElement("button");
      action.textContent = "Return item";
      action.addEventListener("click", () => {
        selectedId = loan.id;
        confirmation.returnValue = "cancel";
        document.querySelector("#confirm-label").textContent =
          `Return ${loan.name} ${loan.id} from ${loan.member}?`;
        confirmation.showModal();
      });
      row.append(action);
    }
    list.append(row);
  }
}

confirmation.addEventListener("close", () => {
  if (confirmation.returnValue === "return") {
    returnedIds.add(selectedId);
    localStorage.setItem(storageKey, JSON.stringify([...returnedIds]));
    renderLoans();
  }
});
renderLoans();
