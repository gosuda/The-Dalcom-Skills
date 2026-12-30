# chinese.md, clreq, PingFang, Ant Design 6, Mini Programs

Mainland & CJK Chinese production UI reference loaded via `cjk.md` (grounded 2026-08-26; trends snapshot 2026-04-29). Mainland traffic is 99.4% mobile across `1.125 B` users (`7.97 hr/day` mobile, `602 M` GenAI users; CNNIC 57th report, Dec 2025), making mobile/Mini Program the primary transactional surface.

## 1-2. Screen CSS and locale-accurate fonts

Chinese composes on an unspaced character-square grid; always tag `lang="zh-Hans"` / `zh-Hant` / `zh-HK` so OpenType `locl` never renders JP shinjitai (`直 / 骨 / 黄`) or TC strokes on SC copy, and engage `halt`/`hwid` for mixed CJK/Latin punctuation (`。 ，`):

```css
:lang(zh) {
  text-justify: inter-character;   /* inter-word is a no-op */
  line-break: strict;
  word-break: normal;
  hanging-punctuation: allow-end;
  line-height: 1.7;
  letter-spacing: 0;
}
```

Font licensing & stacks:
- `Source Han Sans 2.005` (2025-06-18, variable + 7 weights, Source Sans 3 Latin, SC/TC/HK/JP/KR, SIL OFL): safest self-hosted webfont default.
- `PingFang SC/TC/HK` (6 weights; private `PingFangUI.ttc` on iOS 18+, resolved via `-apple-system`; webfont redistribution forbidden) and `Microsoft YaHei UI` (Windows 11 system stack only).
- `OPPO Sans 4.0` (free commercial, SC/TC/JP/KR), `HarmonyOS Sans` (royalty-free Huawei EULA: attribution required, no modification or standalone resale), `MiSans` (10-weight variable, proprietary Xiaomi EULA—NOT SIL OFL: attribution + bundled license file required, redistribution forbidden).

## 3-4. Chinese design systems and Mini Program constraints

- Design systems: `Ant Design 6.0` / `6.7.x` (2025-11-22: pure CSS variables default, React 18+, `zeroRuntime` SSR mode, Masonry, `Listy` replacing `List`), `Ant Design X 2.10.x` (AGI RICH paradigm: Role/Intention/Conversation/Hybrid-UI across `@ant-design/x`, `x-markdown`, `x-sdk`, A2UI cards), `TDesign Vue Next 1.21.x` (bicultural lunar-calendar DatePicker `cell` API, ChatEngine/ChatMarkdown, React/Vue/Mobile/Miniprogram), `Arco Design` (`web-react 2.66.18`, `web-vue 2.59.0`, ByteDance dense enterprise), `Element Plus 2.14.7` (`cn.element-plus.org` Vue 3 baseline).
- Mini Programs (WeChat T1 spec, Alipay, Douyin, Xiaohongshu): platform owns chrome including the non-movable upper-right capsule menu (2 color schemes only); 2-5 bottom tabs (4 recommended), `7-9 mm` physical hit targets, system fonts only (`22/17/15/14/12 pt`), restricted chrome brand color, and mandatory visible location + return path.

## 5, 7-10. Auth/forms, ICP/PSB footers, trends, colors, and anti-slop

- Forms & auth: `+86` phone + 30-60s SMS OTP countdown above the fold (email hidden under secondary sign-in); dedicated Real-Name Verification (`实名认证`) screen with camera OCR + confirm and ID-card/passport/driver-license fallbacks.
- Mandatory legal footer (never crop for minimalism): reserve one footer line for `ICP备案` (`京ICP备...号` linked to `https://beian.miit.gov.cn/`) + clickable `公安网备` PSB badge.
- 2025-2026 trends & brand references: ZCool four pillars (`十雅` refined-quiet, `宝藏角落` dense discovery, `数字寒武纪` multimodal AI, `共生关系` human-AI symbiosis; verdigris/iridescent gradients), UISDC Lo-Fi human-hand & authentic Chinese-revival counter-aesthetics, and `sspai.com` product discourse. Brand anchors: Alipay `#0E9DEC`/`#003C8B`, WeChat `#7BB32E` (lime-green), plus medium-confidence third-party refs Bilibili `#FB7299` and Xiaohongshu `#FF2442`.
- Bans: Lunar New Year red+gold as default brand palette, calligraphy body text, ink-wash or dragon/phoenix cosplay, JP or TC fonts on SC content, and unadjusted full-width punctuation gaps in mixed Latin runs (`cjk.md §8`, `anti-slop.md §1.7`).

Sources: `w3.org/TR/clreq`, `developer.mozilla.org/CSS/text-justify`, `developer.apple.com/forums/thread/758189`, `github.com/adobe-fonts/source-han-sans`, `github.com/huawei-fonts/HarmonyOS-Sans`, `github.com/xiaomi-fonts/MiSans`, `hyperos.mi.com/font`, `github.com/ant-design/ant-design/issues/55804`, `ant.design`, `ant-design-x.antgroup.com/changelog`, `github.com/Tencent/tdesign-vue-next/releases`, `arco.design`, `element-plus.org`, `developers.weixin.qq.com/miniprogram/en/design`, `english.www.gov.cn` (CNNIC 57th), `tmogroup.asia/insights/china-icp-license`, `appinchina.co/blog/the-complete-guide-to-china-icp-filing-traffic-compliance`, `zcool.com.cn/article/ZMTYyNDU3Mg==`, `uisdc.com/2025-visual-design-trend`, `sspai.com`.
