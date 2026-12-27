import { ensureBlogSchema, listBlogPosts, findBlogPost } from "../_shared/blog-cms-records.js";
import { blogHtml } from "../_shared/blog-cms-render.js";
import { composePage } from "../_shared/blog-cms-page.js";
import {englishAltFor} from "../_shared/media-alt.js";
import { prepareBlogPost, renderBlogListing, reviewedCoverAlt, withInformationalIntent, withReviewedCover } from "../_shared/blog-route-view.js";

// Keep these exports for the existing runtime regression test and for any
// external compatibility import. The implementation lives in one shared view
// module so the route itself stays a request/data-orchestration boundary.
export { prepareBlogPost, renderBlogListing, reviewedCoverAlt, withInformationalIntent, withReviewedCover };

async function assetHtml(context,path){
 const url=new URL(path,context.request.url);
 const res=await context.env.ASSETS.fetch(new Request(url.toString()));
 if(!res.ok)throw Error("Asset template is unavailable: "+res.status);
 return await res.text();
}
function response(html,status=200){
 // The live D1 route must obey the release's robots gate. It previously
 // returned noindex regardless of the published page indexing setting.
 const canIndex=status===200&&/<meta name="robots" content="index,follow">/i.test(html);
 return new Response(html,{status,headers:{"content-type":"text/html; charset=UTF-8","cache-control":"public, max-age=90","x-robots-tag":canIndex?"index,follow":"noindex,follow","x-content-type-options":"nosniff"}});
}
export async function onRequestGet(context){
 // Static build output is the default source of public Blog pages. The D1
 // runtime renderer remains available only as an explicit, reviewed switch.
 const runtimeMode=String(context.env.XUYI_BLOG_RUNTIME_MODE||"static").trim().toLowerCase();
 if(runtimeMode!=="dynamic")return context.next();
 if(!context.env.XUYI_DB)return context.next();
 const pathname=new URL(context.request.url).pathname;
 const tail=pathname.replace(/^\/blog\/?/,"").replace(/\/$/,"");
 if(tail&&(!/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(tail)))return context.next();
 const db=context.env.XUYI_DB;
 try{
  await ensureBlogSchema(db);
  if(tail){
   const post=await findBlogPost(db,tail);
   if(!post)return context.next(); // older catalog articles remain in immutable static build
   if(post.status!=="published")return response("<!doctype html><html lang='en'><head><meta name='robots' content='noindex'><title>Article unavailable</title></head><body><p>Article unavailable.</p><a href='/blog/'>Back to Blog</a></body></html>",404);
   // Use THIS article's static shell so the live D1 article preserves the
   // exact configured-language hreflang cluster, not the /blog/ index alternates.
   // D1-only articles with no approved translations intentionally get no
   // alternate links until localized pages are actually published.
   let shell;
   try{
    shell=await assetHtml(context,"/blog/"+tail+"/index.html");
    const origin=new URL(context.request.url).origin;
    if(!shell.includes('<link rel="canonical" href="'+origin+'/blog/'+tail+'/">'))
     throw Error("Article shell missing or mismatched");
   }catch{
    shell=(await assetHtml(context,"/blog/index.html"))
      .replace(/<link rel="alternate"\s+hreflang="[^"]+"\s+href="[^"]+">/g,"");
   }
   // The route slug, not an editable content_json field, identifies which
   // article is published and which source-reviewed notes belong to it.
   const published=prepareBlogPost({...post,slug:tail});
    published.coverAlt=reviewedCoverAlt(published)||published.coverAlt||await englishAltFor(db,published.cover);   return response(composePage(shell,blogHtml(published),published,"/blog/"+tail+"/"));
  }
  const posts=(await listBlogPosts(db,"published")).map(prepareBlogPost);
  if(!posts.length)return context.next();
   for(const post of posts)post.coverAlt=reviewedCoverAlt(post)||post.coverAlt||await englishAltFor(db,post.cover);  const template=await assetHtml(context,"/blog/index.html");
  // One shared page header, followed directly by the D1-owned article grid.
  const body=renderBlogListing(posts);
  return response(composePage(template,body,null,"/blog/"));
 }catch(error){
  // Availability of the site must not depend on D1; untouched static pages stay accessible.
  return context.next();
 }
}
