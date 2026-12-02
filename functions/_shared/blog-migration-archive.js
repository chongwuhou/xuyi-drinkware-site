// Archived Blog migration fixture, kept outside runtime rendering.
// The source is split into bounded JSON chunks so the history remains
// reviewable and portable through repository/API size limits.
import GUIDES_01 from "../../data/archive/blog-migration-20261202/blog-guides-01.json" with {type:"json"};
import GUIDES_02 from "../../data/archive/blog-migration-20261202/blog-guides-02.json" with {type:"json"};
import GUIDES_03 from "../../data/archive/blog-migration-20261202/blog-guides-03.json" with {type:"json"};
import GUIDES_04 from "../../data/archive/blog-migration-20261202/blog-guides-04.json" with {type:"json"};
import GUIDES_05 from "../../data/archive/blog-migration-20261202/blog-guides-05.json" with {type:"json"};
import GUIDES_06 from "../../data/archive/blog-migration-20261202/blog-guides-06.json" with {type:"json"};
import GUIDES_07 from "../../data/archive/blog-migration-20261202/blog-guides-07.json" with {type:"json"};

export const BLOG_GUIDES = [
  ...GUIDES_01,
  ...GUIDES_02,
  ...GUIDES_03,
  ...GUIDES_04,
  ...GUIDES_05,
  ...GUIDES_06,
  ...GUIDES_07
];
