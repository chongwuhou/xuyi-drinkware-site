// Blog route view rules shared by the optional dynamic fallback.
//
// D1 remains the content owner. This module only applies reviewed, conditional
// presentation rules and emits the listing shell; it never writes D1 or R2.
import COVER_OVERRIDES from "../../data/blog-cover-overrides.json" with {type:"json"};
import PHOTO_CORRECTIONS from "../../data/blog-photo-corrections.json" with {type:"json"};
import SHAKER_IMAGES from "../../data/gpt-reviewed-shaker-hd-20261013.json" with {type:"json"};
import SEARCH_ROLES from "../../data/search-intent-three-landing-roles.json" with {type:"json"};
import { blogCard } from "./blog-cms.js";

// D1 text is authoritative. Only the original reviewed headline and
// description acquire the approved informational search-intent wording.
export function withInformationalIntent(post){
 if(post?.slug!=="sports-water-bottle-customization")return post;
 const role=SEARCH_ROLES.languages.en.blog;
 if(post.title!==role.baseline.title || post.description!==role.baseline.description)return post;
 return {...post,title:role.preferred.title,description:role.preferred.description};
}

// Presentation-only legacy cover corrections. An owner-selected D1 cover
// always wins; these rules match the exact old path before changing anything.
const ORIGINAL_COVERS=Object.freeze({
 "plastic-bottle-material-selection":"/media/ppt/slide-066.webp",
 "custom-logo-water-bottle-checklist":"/media/ppt/slide-061.webp",
 "tritan-vs-pp-petg-pc":"/media/ppt/slide-037.webp",
 "water-bottle-lid-leakproof-testing":"/media/ppt/slide-055.webp",
 "custom-water-bottle-moq-pricing":"/media/ppt/slide-061.webp",
 "water-bottle-quality-control-checklist":"/media/ppt/slide-030.webp",
 "custom-water-bottle-export-packaging":"/media/ppt/slide-059.webp",
 "how-to-start-private-label-water-bottle-brand":"/media/ppt/slide-049.webp"
});

export function withReviewedCover(post){
 const approved=PHOTO_CORRECTIONS[post?.slug];
 if(approved?.runtime && post.cover===approved.baseline)
  return {...post,cover:approved.photo,coverAlt:approved.alt||post.coverAlt};
 const old=ORIGINAL_COVERS[post.slug],newCover=COVER_OVERRIDES[post.slug];
 if(old && newCover && post.cover===old)return {...post,cover:newCover};
 // This old shaker row has one reviewed replacement, also guarded by the
 // exact baseline path so a later CMS image is never overwritten.
 if(post.slug==="shaker-bottle-wholesale"){
  const photo=SHAKER_IMAGES.approved.find(x=>x.old==="/media/ppt/slide-091.webp");
  if(photo && post.cover===photo.old)return {...post,cover:photo.new};
 }
 return post;
}

export function reviewedCoverAlt(post){
 const approved=PHOTO_CORRECTIONS[post?.slug];
 return approved && post?.cover===approved.photo ? approved.alt : "";
}

export function prepareBlogPost(post){
 return withInformationalIntent(withReviewedCover(post));
}

export function renderBlogListing(posts){
 let body='<section class="page-intro"><div class="shell"><div class="breadcrumb"><a href="/">Home</a> / Blog</div><span class="eyebrow">XUYI · PLASTIC DRINKWARE</span><h1>Water Bottle Buying Guides</h1><p>Practical guides to material choice, wholesale sourcing, OEM customization and quality assurance.</p></div></section>';
 body+='<section class="section blog-listing"><div class="shell"><div class="blog-listing__grid">'+posts.map(blogCard).join('')+'</div></div></section>';
 return body;
}
