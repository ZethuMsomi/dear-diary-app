// Confirm before submitting forms marked with data-confirm (delete actions).
document.querySelectorAll("form[data-confirm]").forEach(function (form) {
  form.addEventListener("submit", function (event) {
    if (!window.confirm(form.dataset.confirm)) {
      event.preventDefault();
    }
  });
});

// Live character counter for the diary entry textarea.
var textarea = document.getElementById("content");
var counter = document.getElementById("char-count");
if (textarea && counter) {
  var update = function () { counter.textContent = textarea.value.length; };
  textarea.addEventListener("input", update);
  update();
}
