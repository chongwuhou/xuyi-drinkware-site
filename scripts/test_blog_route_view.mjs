import assert from "node:assert/strict";
import { prepareBlogPost, renderBlogListing, withInformationalIntent } from "../functions/_shared/blog-route-view.js";

const baseline={
 slug:"sports-water-bottle-customization",
 title:"How to Customize Sports Water Bottles",
 description:"A practical B2B guide to custom sports water bottle sourcing and approval.",
 cover:"/media/blog/approved.webp",
 coverAlt:"Approved bottle photo"
};
const prepared=prepareBlogPost(baseline);
assert.equal(prepared.slug,baseline.slug);
assert.equal(prepared.cover,baseline.cover,"owner-selected cover must remain unchanged");
assert.equal(withInformationalIntent({...baseline,title:"OWNER TITLE"}).title,"OWNER TITLE");
const html=renderBlogListing([prepared]);
assert.equal((html.match(/class="news-card"/g)||[]).length,1);
assert(html.includes("/blog/sports-water-bottle-customization/"));
assert(html.includes('width="1200" height="800"'));
console.log("XUYI_BLOG_ROUTE_VIEW_PASSED");
