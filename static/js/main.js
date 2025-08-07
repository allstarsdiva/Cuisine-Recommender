document.addEventListener("DOMContentLoaded", function () {
  const form = document.querySelector("form");
  const input = document.querySelector("input[name='cuisine']");

  form.addEventListener("submit", function (event) {
    const value = input.value.trim();
    if (value === "") {
      event.preventDefault();
      alert("Please enter a cuisine before searching.");
      input.focus();
    }
  });
});
