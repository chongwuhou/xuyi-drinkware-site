import assert from "node:assert/strict";
import { daily20261230PackagingComponentPatch, repairTranslationText } from "../functions/_shared/blog-source-repairs.js";

const resource = "page:/blog/what-should-buyers-verify-on-a-custom-water-bottle-packaging-sample-before-bulk-printing/";
const cases = [
  ["es", "Marque cada componente temporal, sin etiqueta o sustituido en el registro de aprobación.", "Marque en el registro de aprobación cada componente temporal, sin imprimir o sin marcar, o sustituido."],
  ["pt", "Marque cada componente temporário, sem etiqueta ou substituído no registo de aprovação.", "Assinale no registo de aprovação cada componente temporário, sem impressão ou sem marcação, ou substituído."],
  ["ru", "Отметьте временные, белые или заменённые детали.", "Отметьте в записи об утверждении все временные, немаркированные или заменённые компоненты."],
  ["tr", "Geçici, beyaz veya ikame parçaları işaretleyin.", "Onay kaydında geçici, etiketi veya baskısı olmayan ya da ikame edilen her bileşeni işaretleyin."]
];

for (const [locale, oldText, newText] of cases) {
  const original = {
    title: "keep title",
    checklist: ["keep item 1", "keep item 2", oldText, "keep item 4", "keep item 5", "keep item 6", "keep item 7", "keep item 8", "keep item 9", "keep item 10"],
    mainHtml: "<li>" + oldText + "</li><li>" + oldText + "</li>",
    ownerField: "keep owner value"
  };
  const repaired = daily20261230PackagingComponentPatch(original, locale, resource);
  assert.equal(repaired.state, "changed");
  assert.equal(repaired.content.checklist[2], newText);
  assert.equal((repaired.content.mainHtml.split(newText).length - 1), 2);
  assert.equal(repaired.content.ownerField, original.ownerField);
  assert.equal(original.checklist[2], oldText);

  // Exercise the production translation pipeline too; this catches scope errors
  // in neighboring guarded repair stages before the CMS route is called.
  const integrated = repairTranslationText(original, locale, resource);
  assert.equal(integrated.state, "changed");
  assert.equal(integrated.content.checklist[2], newText);
  assert.equal((integrated.content.mainHtml.split(newText).length - 1), 2);

  const already = daily20261230PackagingComponentPatch(repaired.content, locale, resource);
  assert.equal(already.state, "already-correct");
  assert.deepEqual(already.content, repaired.content);

  const ownerEdited = {
    ...original,
    mainHtml: "<li>" + oldText + "</li><li>人工已修改的审批项</li>"
  };
  const skipped = daily20261230PackagingComponentPatch(ownerEdited, locale, resource);
  assert.equal(skipped.state, "skipped-owner-edited");
  assert.deepEqual(skipped.content, ownerEdited);

  const unrelated = daily20261230PackagingComponentPatch(original, locale, "page:/blog/other/");
  assert.equal(unrelated.state, "not-targeted");
  assert.deepEqual(unrelated.content, original);
}

console.log("XUYI_PACKAGING_COMPONENT_TRANSLATION_GUARD_PASSED");
