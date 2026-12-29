import assert from "node:assert/strict";
import {validateReviewedTranslationContent} from "../functions/_shared/blog-batch-content-contract.js";

const section = (i, paragraph = `Translated buyer decision ${i} with enough distinct information for this reviewed contract.`) =>
  `<section class="blog-section"><h2>Section ${i}</h2><p>${paragraph}</p></section>`;
const html = ({faqAnswer = "Respuesta traducida", product = "cp03001"} = {}) => [
  Array.from({length: 7}, (_, i) => section(i + 1)).join(""),
  `<section class="blog-checklist">${Array.from({length: 10}, (_, i) => `<li>Compruebe el punto ${i + 1}</li>`).join("")}</section>`,
  `<section class="blog-faq"><details><summary>¿Qué debe confirmar?</summary><p>${faqAnswer}</p></details><details><summary>¿Qué muestra?</summary><p>Respuesta dos</p></details><details><summary>¿Qué embalaje?</summary><p>Respuesta tres</p></details><details><summary>¿Qué registro?</summary><p>Respuesta cuatro</p></details></section>`,
  `<section class="blog-evidence" id="primary-sources"><a href="https://asq.org/quality-resources/check-sheet">A</a><a href="https://www.fefco.org/technical-information/fefco-code">B</a><a href="https://www.fda.gov/food/packaging-food-contact-substances-fcs/determining-regulatory-status-components-food-contact-material">C</a></section>`,
  `<section class="blog-related"><article class="blog-related__item"><a href="/es/blog/one/">One</a></article><article class="blog-related__item"><a href="/es/blog/two/">Two</a></article><article class="blog-related__item"><a href="/es/blog/three/">Three</a></article></section>`,
  `<a class="blog-editorial__product-link" href="/es/products/cp01001/">CP01001</a><a class="blog-editorial__product-link" href="/es/products/cp02001/">CP02001</a><a class="blog-editorial__product-link" href="/es/products/${product}/">CP03001</a>`,
].join("");
const post = {
  slug: "fixture",
  sections: Array.from({length: 7}, (_, i) => ({heading: `Section ${i + 1}`, paragraph: `Source paragraph ${i + 1}`})),
  checklist: Array.from({length: 10}, (_, i) => `Check source ${i + 1}`),
  faqs: [
    {question: "What must be confirmed?", answer: "What must be confirmed?"},
    {question: "What sample?", answer: "What sample?"},
    {question: "What packing?", answer: "What packing?"},
    {question: "What record?", answer: "What record?"},
  ],
  product_notes: [{sku: "CP01001"}, {sku: "CP02001"}, {sku: "CP03001"}],
  related: ["one", "two", "three"],
  evidence: {sources: [
    {url: "https://asq.org/quality-resources/check-sheet"},
    {url: "https://www.fefco.org/technical-information/fefco-code"},
    {url: "https://www.fda.gov/food/packaging-food-contact-substances-fcs/determining-regulatory-status-components-food-contact-material"},
  ]},
};

validateReviewedTranslationContent({post, html: html(), locale: "es", localePath: "es"});
assert.throws(() => validateReviewedTranslationContent({post, html: html({faqAnswer: "What must be confirmed?"}), locale: "es", localePath: "es"}), /FAQ answer 1/);
assert.throws(() => validateReviewedTranslationContent({post, html: html({product: "cp99999"}), locale: "es", localePath: "es"}), /product links/);
console.log("XUYI_BLOG_BATCH_CONTENT_CONTRACT_PASSED");

