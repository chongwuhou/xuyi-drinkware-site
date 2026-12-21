import assert from 'node:assert/strict';
import { blogHtml } from '../functions/_shared/blog-cms-render.js';
import { composePage } from '../functions/_shared/blog-cms-page.js';
import { isReviewedPrimaryReference } from '../functions/_shared/blog-primary-reference.js';

const good=['https://support.gs1.org/support/x','https://www.gs1us.org/a','https://www.help.gs1us.org/a','https://asq.org/a','https://www.fefco.org/a'];
const bad=['http://asq.org/a','https://asq.org.example.org/a','https://asq.org@other.example/a','https://unreviewed.asq.org/a','https://www.fefco.org:8443/a','//asq.org/a'];
for(const url of good)assert(isReviewedPrimaryReference(url));
for(const url of bad)assert(!isReviewedPrimaryReference(url));
const post={slug:'source-domain-fixture',updated:'2026-01-01',title:'Source domain fixture',description:'Source domain checks',
  intro:'Fixture',cover:'/media/blog/test.webp',sections:[],editorialEvidence:{title:'Sources',insight:'Read',next_step:'Check',
  sources:[...good,...bad].map((url,i)=>({url,label:'Source '+i}))}};
const body=blogHtml(post);
const html=composePage('<html><head><title>x</title></head><body><main id="main-content"></main></body></html>',body,post,'/blog/source-domain-fixture/');
const graph=JSON.parse(html.match(/<script type="application\/ld\+json">([^<]+)<\/script>/)[1]);
assert.deepEqual(graph.citation.map(item=>item.url),good);
for(const url of good)assert(body.includes('href="'+url+'"'));
for(const url of bad)assert(!body.includes('href="'+url+'"'));
console.log('XUYI_PRIMARY_REFERENCE_EXACT_ORIGINS_PASSED 5 approved, 6 rejected, body/schema agree');
