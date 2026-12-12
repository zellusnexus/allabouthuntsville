const assert = require("node:assert/strict");
const { readFileSync } = require("node:fs");
const { runInNewContext } = require("node:vm");
const html = readFileSync("directory/index.html", "utf8");
const source = html.match(/<script>([\s\S]*?)<\/script>/)[1];
const section = html.split("<!-- directory:cards:start -->")[1].split("<!-- directory:cards:end -->")[0];
const entries = [...section.matchAll(/<li class="entry" id="([^"]+)" data-cities="([^"]+)" data-category="([^"]+)" data-topics="([^"]*)">([\s\S]*?)<\/li>/g)].map(m => ({
  id: m[1], dataset: { cities: m[2], category: m[3], topics: m[4] }, textContent: m[5].replace(/<[^>]+>/g, " ")
}));
assert.equal(entries.length, JSON.parse(readFileSync("directory/listings.json","utf8")).length);
const options = values => values.map(value => ({value}));
const handlers = {};
const status = {};
const form = { hidden: true, elements: {
  q: { value: "" }, city: { value: "", options: options(["", "Huntsville", "Madison"]) },
  category: { value: "", options: options(["", "Home services","Local shops","Food & drink"]) }
}, addEventListener: (evt, cb) => handlers[evt]=cb };
const location = new URL("https://example.test/directory/?q=plumber&city=Madison&category=Home+services#all-listings");
const history = {replaceState: (_,__,url) => {location.href=url.href;}};
const document = {
  querySelector: s => s === "#filters" ? form : status,
  querySelectorAll: s => { assert.equal(s, '.dir-grid[aria-label="Directory listings"] .entry'); return entries; }
};
runInNewContext(source, {document, location, history, URL, URLSearchParams, window:{addEventListener: (evt, cb) => handlers[evt]=cb}});
assert.equal(form.hidden,false);
assert.deepEqual(entries.filter(x => !x.hidden).map(x => x.id).sort(), ["bc-plumbing","conditioned-air-solutions","hiller-plumbing","scott-plumbing"]);
assert.match(status.textContent,/^4 listings$/);
form.elements.q.value="no such place";
handlers.submit({preventDefault(){}});
assert.match(status.textContent,/No matches/);
assert.equal(location.searchParams.get("q"),"no such place");
handlers.reset({preventDefault(){}});
assert.equal(entries.filter(x => !x.hidden).length,entries.length);
assert.equal(location.search,"");
assert.equal(location.hash,"#all-listings");
console.log("Directory filter checks passed: topic, city, no-match, and URL reset");
