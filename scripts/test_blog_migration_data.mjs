#!/usr/bin/env node
// The migration must prepare historical fields only for an untouched source
// row and must not reattach source overlays after an owner edits the body.
import { reviewedEditorialPatch } from "../functions/_shared/blog-migration-data.js";
import guides from "../data/archive/blog-migration-20261202/blog-guides.json" with {type:"json"};

const source=guides.find(row=>row.slug==="plastic-bottle-material-selection");
if(!source)throw new Error("migration fixture source guide missing");
const pristine=reviewedEditorialPatch({slug:source.slug,intro:source.intro,sections:source.sections,cover:"/media/ppt/slide-066.webp"});
for(const key of ["editorialEvidence","buyerDecisionTable","depthEvidence","reviewed_inline"])
 if(!pristine[key])throw new Error("untouched source row did not receive "+key);
if(pristine.editorial_source_version!==2)throw new Error("migration version missing");
const ownerEdited=reviewedEditorialPatch({slug:source.slug,intro:"Owner-approved copy",sections:[],cover:"/media/ppt/slide-066.webp",editorial_source_version:0});
for(const key of ["editorialEvidence","buyerDecisionTable","depthEvidence","reviewed_inline"])
 if(ownerEdited[key])throw new Error("owner-edited row received legacy "+key);
console.log("XUYI_BLOG_MIGRATION_DATA_PASSED");
