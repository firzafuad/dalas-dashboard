window.dccFunctions = window.dccFunctions || {};
window.dccFunctions.monthFormat = function(value) {
    const year = Math.floor(value/12);
    const month = value%12+1;

    return `${2021+year}-${month}`;
}