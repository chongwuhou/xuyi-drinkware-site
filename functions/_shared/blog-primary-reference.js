// One exact HTTPS-origin policy for static, dynamic and structured primary citations.
import policy from '../../contracts/blog-primary-reference-origins.json' with {type:'json'};
export const isReviewedPrimaryReference = url =>
  typeof url === 'string' && policy.httpsOrigins.some(origin => url.startsWith(origin));
