import assert from "node:assert/strict";
import { daily20261230MetaDescriptionPatch } from "../functions/_shared/blog-source-repairs.js";

const route = "page:/blog/what-should-buyers-confirm-about-custom-water-bottle-mold-ownership-before-tooling-costs/";
const oldDescription = "Практическое B2B-руководство для проверки поставщика, образца и доказательств до оптового заказа.";
const nextDescription = "Практический B2B-чек-лист: что проверить в объёме работ, праве собственности, хранении, образцах и переносе формы до оплаты оснастки.";

const original = { title: "keep title", description: oldDescription, mainHtml: "<p>keep owner HTML</p>" };
const repaired = daily20261230MetaDescriptionPatch(original, "ru", route);
assert.equal(repaired.state, "changed");
assert.equal(repaired.content.description, nextDescription);
assert.equal(repaired.content.mainHtml, original.mainHtml);
assert.equal(original.description, oldDescription);

const already = daily20261230MetaDescriptionPatch(repaired.content, "ru", route);
assert.equal(already.state, "already-correct");
assert.deepEqual(already.content, repaired.content);

const ownerEdited = { ...original, description: "人工已审核的俄语描述" };
const skipped = daily20261230MetaDescriptionPatch(ownerEdited, "ru", route);
assert.equal(skipped.state, "skipped-owner-edited");
assert.deepEqual(skipped.content, ownerEdited);

console.log("XUYI_BLOG_META_DESCRIPTION_REPAIR_GUARD_PASSED");
