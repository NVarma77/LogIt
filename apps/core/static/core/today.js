// Start the date box on this device's date. The server only knows the time in UTC, where a US evening
// is already tomorrow. Without JavaScript the box keeps the server's date.
const dateBox = document.querySelector("#id_date");
// Pressing Back can bring back a date you picked, so only replace the one the server sent.
if (dateBox.value === dateBox.defaultValue) {
  const now = new Date();
  dateBox.valueAsDate = new Date(Date.UTC(now.getFullYear(), now.getMonth(), now.getDate()));
}
