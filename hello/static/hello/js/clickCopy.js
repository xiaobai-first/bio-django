function clickCopy() {
  var text = document.getElementById("output");
  if (!text) {
    return;
  }
  text.select();
  if (navigator.clipboard && navigator.clipboard.writeText) {
    navigator.clipboard.writeText(text.value);
    return;
  }
  document.execCommand("Copy");
}
