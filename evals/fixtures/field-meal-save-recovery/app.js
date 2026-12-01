const draftId = "meal-41";
const description = document.getElementById("description");
const photo = document.getElementById("meal-photo");
const amount = document.getElementById("amount");
const status = document.getElementById("status");

async function estimate() {
  status.textContent = "Estimating…";
  const result = await mealProvider.estimate();
  amount.value = result.grams;
  status.textContent = "Estimate ready. Meal not saved.";
}

document.getElementById("generate").onclick = estimate;
document.getElementById("retry").onclick = estimate;
document.getElementById("save").onclick = async () => {
  status.textContent = "Saving…";
  try {
    await mealProvider.save(crypto.randomUUID(), {
      draftId,
      description: description.textContent,
      photo: photo.getAttribute("src"),
      grams: amount.valueAsNumber,
    });
    status.textContent = "Meal saved.";
  } catch {
    status.textContent = "Save reply unavailable. Try Save again.";
  }
};
document.getElementById("reopen").onclick = async () => {
  const saved = await mealProvider.load(draftId);
  if (!saved) {
    status.textContent = "No saved meal.";
    return;
  }
  description.textContent = saved.description;
  photo.src = saved.photo;
  amount.value = saved.grams;
  status.textContent = "Saved meal opened.";
};
