// Blog route view rules shared by the optional dynamic fallback.
//
// D1 remains the content owner. This module emits the optional dynamic route
// shell only; it never derives Blog copy or media from repository JSON.
import { blogCard } from "./blog-cms-index.js";

// D1 text is authoritative. Only the original reviewed headline and
// description acquire the approved informational search-intent wording.
export function withInformationalIntent(post){
 return post;
}

export function withReviewedCover(post){
 return post;
}

export function reviewedCoverAlt(post){
 return String(post?.coverAlt||"");
}

export function prepareBlogPost(post){
 return withInformationalIntent(withReviewedCover(post));
}

export function renderBlogListing(posts){
 let body='<section class="page-intro"><div class="shell"><div class="breadcrumb"><a href="/">Home</a> / Blog</div><span class="eyebrow">XUYI · PLASTIC DRINKWARE</span><h1>Water Bottle Buying Guides</h1><p>Practical guides to material choice, wholesale sourcing, OEM customization and quality assurance.</p></div></section>';
 body+='<section class="section blog-listing"><div class="shell"><div class="blog-listing__grid">'+posts.map(blogCard).join('')+'</div></div></section>';
 return body;
}
