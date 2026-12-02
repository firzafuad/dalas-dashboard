window.dccFunctions = window.dccFunctions || {};
window.dccFunctions.dateFormat = function(value) {
    const date = new Date(value * 1000);
    const options = {
        year: "numeric",
        month: "numeric",
        day: "numeric",
    };

    return date.toLocaleDateString("en-GB", options).replaceAll("/", "-");
}