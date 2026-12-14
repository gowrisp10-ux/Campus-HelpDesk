// Auto-dismiss flash messages after 5 seconds.
document.addEventListener("DOMContentLoaded", function () {
  document.querySelectorAll(".alert-dismissible").forEach(function (el) {
    setTimeout(function () {
      bootstrap.Alert.getOrCreateInstance(el).close();
    }, 5000);
  });

  // Live character counter for the ticket description.
  var desc = document.getElementById("description");
  var counter = document.getElementById("desc-count");
  if (desc && counter) {
    var update = function () { counter.textContent = desc.value.length + " / 5000"; };
    desc.addEventListener("input", update);
    update();
  }

  // Prevent double submits.
  document.querySelectorAll("form").forEach(function (f) {
    f.addEventListener("submit", function () {
      var b = f.querySelector("[type=submit]");
      if (b && f.checkValidity()) { setTimeout(function () { b.disabled = true; }, 0); }
    });
  });
});
