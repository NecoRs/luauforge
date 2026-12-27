# LuauForge

![LuauForge](.claude-plugin/icon.png)

إضافة (plugin) تجعل Claude يعمل معك كمهندس رئيسي على لعبة Roblox: يصمم الأنظمة، ويكتب Luau كاملًا، ويراجع الأمان والأداء، ويصحح الأخطاء من جذورها، ويتحقق من كل API في التوثيق الرسمي قبل استخدامه.

## التثبيت

داخل Claude Code:

```
/plugin install luauforge --marketplace NecoRs/luauforge
```

## المهارات

| المهارة | متى تعمل | مثال |
| --- | --- | --- |
| `roblox-engineer` | بناء نظام أو تعديله، أو اختيار بنية | «ابنِ نظام Inventory مع حفظ البيانات» |
| `roblox-debug` | خطأ أو سلوك غير متوقع | «السكربت يعطيني attempt to index nil» |
| `roblox-review` | فحص كود موجود قبل النشر | «هل نظام التداول هذا آمن؟» |
| `roblox-updates` | معرفة الجديد وحالة الميزات | «ما الجديد في Roblox هذا الأسبوع؟» |

تعمل المهارات تلقائيًا حسب طلبك، ولا تحتاج إلى كتابة اسمها.

## ما بداخلها أيضًا

- RemoteGuard: كود جاهز للتحقق من بيانات الـ Remotes وتحديد معدل الطلبات، في `references/remote-guard.md`.
- خطوات التحقق من كل API في صفحات Roblox الرسمية قبل استخدامه.
- مراجع مختصرة: الأمان، والبيانات والاقتصاد، وServer Authority، والأداء، والبنية، والاختبار، وStudio MCP، وحالة الـ APIs.

## الربط مع Roblox Studio

خادم MCP مدمج في Roblox Studio ويعمل على جهازك فقط. لذلك يحتاج Claude Desktop أو Claude Code على الجهاز نفسه، ولا يعمل من المتصفح أو الجوال. التفعيل من Studio: **Assistant** ثم **…** ثم **Manage MCP Servers** ثم **Enable Studio as MCP server**، وبعدها **Quick connect**.

بدون هذا الربط تعمل الإضافة بشكل طبيعي، ويعطيك Claude الأكواد وخطوات التركيب اليدوي.

## In English

A Claude plugin with four skills for Roblox development: building systems, debugging, code review and platform updates. It checks engine APIs against the official `Roblox/creator-docs` repository, applies server-side security and data-safety rules, and reports honestly what was tested. It replies in the language you write in. No account or API key is needed. The plugin contains only text and images, and runs no programs of its own.

## الخصوصية والدعم

لا يجمع LuauForge أي بيانات ولا يرسلها إلى ناشره. التفاصيل في [سياسة الخصوصية](PRIVACY.md). LuauForge collects no data: see the [privacy policy](PRIVACY.md).

للمشاكل والأسئلة والبلاغات الأمنية: [GitHub Issues](https://github.com/NecoRs/luauforge/issues). لا تكتب في البلاغ كلمات مرور أو مفاتيح API.

## الرخصة

MIT. النص في ملف `LICENSE`. هذه الإضافة مستقلة وليست تابعة لـ Roblox Corporation. LuauForge is not affiliated with Roblox Corporation.
