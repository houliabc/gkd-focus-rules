# -*- coding: utf-8 -*-
"""生成 GKD 订阅文件 gkd.json（多 App 自律规则 v13）

包含 4 个 App：抖音精选、小红书、B站、微信（视频号自动返回）
.

v5 变更：
  * 抖音精选：删除「拍摄页」相关两组（中间「+」创作放行）；首页不再直接弹回「我」，
    改为「首页=搜索中转」状态机：
       - 从「我/消息」等安全页点到首页 → 自动点右上角搜索进 SearchResultActivity
       - 从搜索页返回首页 → 自动点「我」弹回
       - DetailActivity 播放页：顶栏没有 et_search_kw（搜索进入的才有）→ 按返回；
         搜索进入的放行
  * 新增 小红书：启动→我；首页 Home → 自动进全局搜索；从搜索返回 → 点我弹回；
    笔记详情 NoteDetailActivity 非搜索状态进入 → 按返回（搜索进入的放行）
  * 两个 App 写在同一个订阅 2026122701 里

v12 变更（微信 视频号）：
  * 新增第 4 个 App 微信 com.tencent.mm：进入视频号任意页面（信息流/单条/直播/短剧/主页/消息等
    其 activity 清单 WX_FINDER_ACTIVITIES）→ 立刻 action=back 返回
  * 关键：HyperOS 上微信 8.0.81 无障碍节点树被隐藏（rootInActiveWindow 只有一个空壳根节点），
    选择器改为 [childCount=0][depth=0]，配合 activityIds 限定页面
v13 变更：补充视频号「我」FinderSelfUI、「消息」FinderWxMsgUI 两个 activityId

GKD 状态机机制备忘（源码 ResolvedRule.kt / A11yState.kt）：
  * lastTriggerRule 是全局单例：任意 rule 触发（action=none 的触发器也返回 true）就会改写
  * 规则的 preKeys = 同组 + scopeKeys 指定组中 key 匹配的规则（仅已启用组、同一 App）
  * 若 preRules 非空且 lastTriggerRule 不在其中 → 规则跳过
  * excludeAllMatches：列出的选择器全部不匹配才放行
  * 规则求值顺序 = JSON 中声明顺序（所有 order 都是 0，稳定排序）
"""
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DY_MAIN = "com.ss.android.ugc.aweme.main.MainActivity"
DY_SEARCH = "com.ss.android.ugc.aweme.search.activity.SearchResultActivity"
DY_DETAIL = "com.ss.android.ugc.aweme.detail.ui.DetailActivity"
DY_FLOW = "com.bytedance.ies.ugc.aweme.photos.detail.flow.page.FlowPageActivity"
DY_H5 = "com.bytedance.android.anniex.container.AnnieXHostActivity"
DY_PROFILE = "com.ss.android.ugc.aweme.profile.ui.UserProfileActivity"

XHS_MAIN = "com.xingin.xhs.index.v2.IndexActivityV2"
XHS_SEARCH = "com.xingin.alioth.search.GlobalSearchActivity"
XHS_NOTE = "com.xingin.matrix.notedetail.NoteDetailActivity"
XHS_RN = "com.xingin.reactnative.ui.XhsReactTranslucentActivity"  # Market 优惠券弹窗(RN)

# --------------------------------------------------------------------------
# 抖音精选 (com.ss.android.yumme.video)
# --------------------------------------------------------------------------
douyin_groups = [
    # ---- 启动：先于其它规则求值，把 lastTriggerRule 置为启动规则 ----
    {
        "key": 1,
        "name": "启动后自动进入「我」",
        "desc": "每次进入抖音精选，20 秒内自动点击底部「我」一次",
        "matchTime": 20000,
        "actionMaximum": 1,
        "resetMatch": "app",
        "matchRoot": True,
        "rules": [
            {"key": 11, "action": "click", "matches": ['[text="我"][vid="qyk"]']},
        ],
    },
    {
        "key": 8,
        "name": "启动后快速进入「我」(事件节点起查)",
        "desc": "冷启动时从事件节点直接查底部「我」，减少等待首屏动画的时间",
        "matchTime": 20000,
        "actionMaximum": 1,
        "resetMatch": "app",
        "activityIds": [DY_MAIN],
        "rules": [
            {"key": 81, "action": "click", "matches": ['[text="我"][vid="qyk"]']},
        ],
    },
    {
        "key": 3,
        "name": "「AI」页自动弹回「我」",
        "desc": "进入 AI 抖音 页后，自动点击底部「我」",
        "resetMatch": "app",
        "matchRoot": True,
        "rules": [
            {"key": 31, "action": "click",
             "matches": ['[text="AI 抖音"]', '[text="我"][vid="qyk"]']},
        ],
    },
    {
        "key": 5,
        "name": "非搜索进入的视频/图文播放页自动返回",
        "desc": "视频 DetailActivity：顶栏没有搜索关键词框(vid=et_search_kw)就自动返回，搜索进入的顶栏有 et_search_kw 直接放行。图文 FlowPageActivity：顶栏无论从哪进都没有搜索框，只能靠状态锚点判断（最近一次是搜索页锚点102才放行）",
        "resetMatch": "app",
        "matchRoot": True,
        "scopeKeys": [1, 8, 3, 6, 10, 11],
        "activityIds": [DY_DETAIL, DY_FLOW],
        "rules": [
            {"key": 51, "action": "back",
             "activityIds": [DY_DETAIL],
             "matches": ['[id="android:id/content"]'],
             "excludeAllMatches": ['[vid="et_search_kw"]']},
            {"key": 52, "name": "非搜索进入的图文详情自动返回", "action": "back",
             "activityIds": [DY_FLOW],
             "matches": ['[id="android:id/content"]'],
             "preKeys": [100, 101, 31, 61, 11, 81, 51, 111]},
        ],
    },
    {
        "key": 6,
        "name": "其他二级页面自动返回",
        "desc": "观看历史/商城/活动等 H5 页、我的主页等二级页面，自动按返回键",
        "resetMatch": "app",
        "matchRoot": True,
        "activityIds": [DY_H5, DY_PROFILE],
        "rules": [
            {"key": 61, "action": "back",
             "matches": ['[id="android:id/content"]']},
        ],
    },
    # ---- 状态锚点：无任何界面操作，只把 lastTriggerRule 刷成对应状态 ----
    # 不写 activityIds：GKD 的 topActivity 偶尔会漏更新，锚点只靠页面独有节点判断更稳
    {
        "key": 10,
        "name": "状态锚点（我页/消息页/搜索页，无操作）",
        "desc": "无感锚点：只记录当前所在页面供首页中转/图文拦截规则判断来源，界面不会有任何变化",
        "resetMatch": "app",
        "matchRoot": True,
        "actionCd": 2000,
        "rules": [
            {"key": 100, "name": "锚点-我页", "action": "none",
             "matches": ['[text="我的主页"][visibleToUser=true]']},
            {"key": 101, "name": "锚点-消息页", "action": "none",
             "matches": ['[vid="ilx"][visibleToUser=true]']},
            {"key": 102, "name": "锚点-搜索页/搜索详情", "action": "none",
             "matches": ['[vid="et_search_kw"]']},
        ],
    },
    # ---- 首页中转 ----
    {
        "key": 11,
        "name": "首页=搜索中转（自动进搜索 / 从搜索返回时弹回我）",
        "desc": "从「我/消息」点到首页 → 自动点右上角搜索；从搜索页返回首页 → 自动点「我」弹回",
        "resetMatch": "app",
        "matchRoot": True,
        "scopeKeys": [1, 8, 3, 5, 6, 10],
        "rules": [
            {
                "key": 110,
                "name": "从「我/消息」进首页 → 自动打开搜索",
                "matches": ['[vid="usg"]', '[desc="搜索"][clickable=true]'],
                # 注意：不能包含启动规则 key(11/81)——否则冷启动时启动规则刚触发完，110 会在同一轮把首页点成搜索页
                "preKeys": [100, 101, 31, 61],
                "action": "click",
            },
            {
                "key": 111,
                "name": "从搜索页返回首页 → 点「我」弹回",
                "matches": ['[vid="usg"]', '[text="我"][vid="qyk"]'],
                "preKeys": [102, 51],
                "action": "click",
            },
        ],
    },
]

# --------------------------------------------------------------------------
# 小红书 (com.xingin.xhs)  —— 待抓快照确认的标记在注释里标注
# --------------------------------------------------------------------------
xhs_groups = [
    {
        "key": 1,
        "name": "启动后自动进入「我」",
        "desc": "每次进入小红书，20 秒内自动点击底部「Me」一次",
        "matchTime": 20000,
        "actionMaximum": 1,
        "resetMatch": "app",
        "matchRoot": True,
        "activityIds": [XHS_MAIN],
        "rules": [
            {"key": 11, "action": "click", "matches": ['[desc="Me"][clickable=true][visibleToUser=true]']},
        ],
    },
    {
        "key": 10,
        "name": "状态锚点（我页/消息页/搜索页，无操作）",
        "desc": "无感锚点：只记录当前所在页面供首页中转/笔记详情拦截判断来源",
        "resetMatch": "app",
        "matchRoot": True,
        "actionCd": 2000,
        "rules": [
            {"key": 100, "name": "锚点-我页", "action": "none",
             "activityIds": [XHS_MAIN],
             "matches": ['[text="Edit Profile"][visibleToUser=true]']},
            {"key": 101, "name": "锚点-消息页", "action": "none",
             "activityIds": [XHS_MAIN],
             "matches": ['[text="Messages"][visibleToUser=true]']},
            {"key": 102, "name": "锚点-搜索页", "action": "none",
             "activityIds": [XHS_SEARCH],
             "matches": ['[desc="Back"][visibleToUser=true]']},
        ],
    },
    {
        "key": 11,
        "name": "首页=搜索中转（自动进搜索 / 从搜索返回时弹回我）",
        "desc": "小红书首页(Explore) → 自动点右上角 Search 进全局搜索；从搜索返回首页 → 自动点「Me」弹回",
        "resetMatch": "app",
        "matchRoot": True,
        "scopeKeys": [1, 10],
        "rules": [
            {
                "key": 110,
                "name": "从「我/消息」进首页 → 自动打开搜索",
                "activityIds": [XHS_MAIN],
                "matches": ['[desc="Explore"][visibleToUser=true]', '[desc="Search"][clickable=true][visibleToUser=true]'],
                "preKeys": [100, 101, 11],
                "action": "click",
            },
            {
                "key": 111,
                "name": "从搜索页返回首页 → 点「Me」弹回",
                "activityIds": [XHS_MAIN],
                "matches": ['[desc="Explore"][visibleToUser=true]', '[desc="Me"][clickable=true][visibleToUser=true]'],
                "preKeys": [102],
                "action": "click",
            },
        ],
    },
    {
        # 实测快照 xhs-market / xhs-market2：
        #   点底部 Market 后先弹出 RN 优惠券弹窗(XhsReactTranslucentActivity，关闭按钮 desc="关闭优惠券")
        #   关掉后 IndexActivityV2 显示市集页：分类行 text="Fashion"/"Sports"/"Food" 可见，底部 tab desc="Me" 可点
        "key": 12,
        "name": "「Market」页自动弹回「我」",
        "desc": "点 Market 进入市集页：先自动关闭优惠券弹窗，再自动点底部「Me」弹回我页",
        "resetMatch": "app",
        "matchRoot": True,
        "rules": [
            {"key": 120, "name": "Market 页 → 点「Me」弹回",
             "activityIds": [XHS_MAIN],
             "matches": ['[text="Fashion"][visibleToUser=true]', '[desc="Me"][clickable=true][visibleToUser=true]'],
             "action": "click"},
            {"key": 121, "name": "关闭 Market 优惠券弹窗",
             "activityIds": [XHS_RN],
             "matches": ['[desc="关闭优惠券"][clickable=true][visibleToUser=true]'],
             "action": "click"},
        ],
    },
    {
        "key": 13,
        "name": "非搜索进入的笔记详情自动返回",
        "desc": "从首页推荐/消息等非搜索入口打开笔记(NoteDetailActivity) → 自动按返回；从全局搜索进入的放行（搜索页锚点状态 102 不在白名单）",
        "resetMatch": "app",
        "matchRoot": True,
        "scopeKeys": [1, 10],
        "activityIds": [XHS_NOTE],
        "rules": [
            {"key": 130, "action": "back",
             "matches": ['[id="android:id/content"]'],
             "preKeys": [100, 101, 11]},
        ],
    },
]

# --------------------------------------------------------------------------
# B站 (tv.danmaku.bili)
# --------------------------------------------------------------------------
BILI_MAIN = "tv.danmaku.bili.MainActivityV2"
BILI_SEARCH = "com.bilibili.search2.main.BiliMainSearchActivity"
BILI_DETAIL = "com.bilibili.ship.theseus.detail.UnitedBizDetailsActivity"

bili_groups = [
    {
        # 底部 tab 描述：desc="首页,5之1,标签" / "关注,5之2,标签" / "发布内容,5之3,标签"(+) /
        #              "会员购,5之4,标签" / "我的,5之5,标签"（FrameLayout clickable=true visibleToUser=true）
        "key": 1,
        "name": "启动后自动进入「我的」",
        "desc": "每次进入B站，20 秒内自动点击底部「我的」tab 一次（首页内容不看）",
        "matchTime": 20000,
        "actionMaximum": 1,
        "resetMatch": "app",
        "matchRoot": True,
        "activityIds": [BILI_MAIN],
        "rules": [
            {"key": 11, "action": "click",
             "matches": ['[desc="我的,5之5,标签"][clickable=true][visibleToUser=true]']},
        ],
    },
    {
        # 第三方订阅 666 的「分段广告-首页推荐视频卡片广告」会点广告卡 ⋯(vid=more) 弹出
        # 底部弹窗「屏蔽推广」，它自己接不上关闭步骤；本规则点「不想看此品类」把它关掉。
        "key": 2,
        "name": "关闭首页「屏蔽推广」弹窗",
        "desc": "首页推荐卡片广告被点开「屏蔽推广」弹窗时，自动点「不想看…」选项关闭并减少该类推广",
        "resetMatch": "app",
        "matchRoot": True,
        "rules": [
            {"key": 21, "action": "click",
             # 选项文案随广告品类变化：不想看此品类 / 不想看盲盒 / 不想看此UP的商品 …… 用前缀匹配
             "matches": ['[text="屏蔽推广"]', '[text^="不想看"]']},
        ],
    },
    {
        "key": 10,
        "name": "状态锚点（我的页/搜索页，无操作）",
        "desc": "无感锚点：只记录当前所在页面，供首页中转/视频详情拦截判断来源，界面不会有任何变化",
        "resetMatch": "app",
        "matchRoot": True,
        "actionCd": 2000,
        "rules": [
            {"key": 100, "name": "锚点-我的页", "action": "none",
             "activityIds": [BILI_MAIN],
             "matches": ['[text="离线缓存"][visibleToUser=true]']},
            {"key": 101, "name": "锚点-搜索页（含搜索结果）", "action": "none",
             "activityIds": [BILI_SEARCH],
             "matches": ['[vid="action_search"][visibleToUser=true]']},
        ],
    },
    {
        # 首页顶部搜索栏：[vid="expand_search"] desc="搜索栏，按钮" clickable bounds 231,148-941,258
        # 底部 tab：[desc="我的,5之5,标签"] clickable
        "key": 11,
        "name": "首页=搜索中转 / 关注·会员购弹回「我的」",
        "desc": "从「我的」点首页 → 自动点顶部搜索栏进搜索页；从搜索页返回首页 → 自动点「我的」弹回；点关注/会员购 → 自动点「我的」弹回。中间「+」(发布内容) 不拦",
        "resetMatch": "app",
        "matchRoot": True,
        "scopeKeys": [1, 10],
        "rules": [
            {
                "key": 110,
                "name": "从「我的」进首页 → 自动打开搜索",
                "activityIds": [BILI_MAIN],
                "matches": ['[vid="expand_search"][visibleToUser=true]', '[desc="搜索栏，按钮"][clickable=true]'],
                # 不包含启动 key 11：冷启动时启动规则点「我的」后不能又被点进搜索
                # 21：从我的进首页时，666 订阅的广告规则可能先弹出「屏蔽推广」弹窗并被 21 关掉，
                #     关掉后状态变成 21，这里照样把首页当中转进搜索
                "preKeys": [100, 21],
                "action": "click",
            },
            {
                "key": 111,
                "name": "从搜索页返回首页 → 点「我的」弹回",
                "activityIds": [BILI_MAIN],
                "matches": ['[vid="expand_search"][visibleToUser=true]', '[desc="我的,5之5,标签"][clickable=true]'],
                "preKeys": [101],
                "action": "click",
            },
            {
                "key": 112,
                "name": "关注页 → 点「我的」弹回",
                "activityIds": [BILI_MAIN],
                # 关注页独有：右上角「发布动态」按钮(vid=fo_publish_menu) + 「最常访问」
                "matches": ['[desc="发布动态"][clickable=true][visibleToUser=true]', '[text="最常访问"][visibleToUser=true]',
                            '[desc="我的,5之5,标签"][clickable=true]'],
                "action": "click",
            },
            {
                "key": 113,
                "name": "会员购页 → 点「我的」弹回",
                "activityIds": [BILI_MAIN],
                "matches": ['[vid="mall_fragment_root_view"][visibleToUser=true]', '[desc="我的,5之5,标签"][clickable=true]'],
                "action": "click",
            },
        ],
    },
    {
        "key": 20,
        "name": "非搜索进入的视频详情自动返回",
        "desc": "视频详情(UnitedBizDetailsActivity)：只有最近状态是搜索页锚点(101)才放行；从我的页/历史/首页推荐/关注等其它入口进入的视频 → 自动按返回",
        "resetMatch": "app",
        "matchRoot": True,
        "scopeKeys": [1, 10],
        "activityIds": [BILI_DETAIL],
        "rules": [
            # 注意：GKD 的 AppRule.matchActivity 在 activityId=null（刚启动/切换瞬间拿不到 activity）时返回 true，
            # 如果 matches 只写通用的 [id="android:id/content"]，null-activity 时会在「我的」页误触 back。
            # 加上详情页独有的 [vid="video_area"] 兜底，保证只可能命中真正的视频详情页。
            {"key": 200, "action": "back",
             "activityIds": [BILI_DETAIL],
             "matches": ['[id="android:id/content"]', '[vid="video_area"]'],
             "preKeys": [100, 11, 21, 110, 111, 112, 113]},
        ],
    },
]

# --------------------------------------------------------------------------
# 微信 (com.tencent.mm)：一进视频号就立刻返回
# --------------------------------------------------------------------------
# 微信 8.0.81 里「视频号」相关的浏览页面（均为 finder 插件的 activity）：
#   * 视频号信息流/相关推荐 feed：FinderShareFeedRelUI（公众号里点视频号视频进入的就是它）
#     以及其它版本/入口的 FinderShareFeedRelUI2 / FinderShareFeedAffinityUI / FinderHome(UI|AffinityUI|AnimUI)
#   * 单条视频详情、长视频：FinderShareFeedDetailUI / FinderSingleFeedDetailUI / FinderLongFeedDetailUI / FinderLongVideoDetailUI
#   * 各类 timeline（关注/朋友赞/相关推荐/个人主页/话题/收藏/专辑）：Finder*TimelineUI 等
#   * 视频号直播、视频号短剧
WX_FINDER_ACTIVITIES = [
    # 主信息流 / 首页 / 视频号「我」「消息」页
    "com.tencent.mm.plugin.finder.ui.FinderShareFeedRelUI",
    "com.tencent.mm.plugin.finder.ui.FinderShareFeedRelUI2",
    "com.tencent.mm.plugin.finder.ui.FinderShareFeedAffinityUI",
    "com.tencent.mm.plugin.finder.ui.FinderHomeUI",
    "com.tencent.mm.plugin.finder.ui.FinderHomeAffinityUI",
    "com.tencent.mm.plugin.finder.ui.FinderHomeAnimUI",
    "com.tencent.mm.plugin.finder.ui.FinderSelfUI",
    "com.tencent.mm.plugin.finder.ui.FinderWxMsgUI",
    # 单条视频详情 / 长视频
    "com.tencent.mm.plugin.finder.ui.FinderShareFeedDetailUI",
    "com.tencent.mm.plugin.finder.ui.FinderSingleFeedDetailUI",
    "com.tencent.mm.plugin.finder.feed.ui.FinderLongFeedDetailUI",
    "com.tencent.mm.plugin.finder.feed.ui.FinderLongVideoDetailUI",
    # 各类 timeline / 相关推荐 / 个人主页 / 关注 / 收藏 / 话题
    "com.tencent.mm.plugin.finder.feed.ui.FinderFeedRelTimelineUI",
    "com.tencent.mm.plugin.finder.feed.ui.FinderFeedRelatedTimelineUI",
    "com.tencent.mm.plugin.finder.feed.ui.FinderRelatedFeedUI",
    "com.tencent.mm.plugin.finder.feed.ui.FinderRelatedTimelineUI",
    "com.tencent.mm.plugin.finder.feed.ui.FinderFollowTimelineUI",
    "com.tencent.mm.plugin.finder.feed.ui.FinderAllTimelineUI",
    "com.tencent.mm.plugin.finder.feed.ui.FinderFriendLikeFeedUI",
    "com.tencent.mm.plugin.finder.feed.ui.FinderFriendLikeTimelineUI",
    "com.tencent.mm.plugin.finder.feed.ui.FinderAlbumTimelineUI",
    "com.tencent.mm.plugin.finder.feed.ui.FinderFavFeedUI",
    "com.tencent.mm.plugin.finder.feed.ui.FinderFavTimelineUI",
    "com.tencent.mm.plugin.finder.feed.ui.FinderLikeFeedGridUI",
    "com.tencent.mm.plugin.finder.feed.ui.FinderProfileTimeLineUI",
    "com.tencent.mm.plugin.finder.feed.ui.FinderProfileAffinityUI",
    "com.tencent.mm.plugin.finder.feed.ui.FinderProfileUI",
    "com.tencent.mm.plugin.finder.feed.ui.FinderTopicFeedUI",
    "com.tencent.mm.plugin.finder.feed.ui.FinderTopicTimelineUI",
    "com.tencent.mm.plugin.finder.wesee.FinderWeSeeHomeUI",
    "com.tencent.mm.plugin.finder.search.FinderFeedSearchUI",
    # 视频号直播
    "com.tencent.mm.plugin.finder.feed.ui.FinderLiveVisitorUI",
    "com.tencent.mm.plugin.finder.feed.ui.FinderLiveVisitorAffinityUI",
    "com.tencent.mm.plugin.finder.feed.ui.FinderLiveVisitorWithoutAffinityUI",
    "com.tencent.mm.plugin.finder.feed.ui.FinderLiveVisitorTopStoryAffinityUI",
    "com.tencent.mm.plugin.finder.feed.ui.FinderLiveReplayUI",
    # 视频号短剧
    "com.tencent.mm.plugin.finder.drama.timeline.FinderNativeDramaTimelineUI",
    "com.tencent.mm.plugin.finder.drama.detail.FinderNativeDramaDetailUI",
]

wechat_groups = [
    {
        "key": 1,
        "name": "打开视频号立刻返回",
        "desc": "只要进入视频号（信息流、单条视频、直播、短剧等，无论从公众号/聊天/搜索哪个入口进）就立刻按返回键退出，防止刷视频号",
        "matchRoot": True,
        "rules": [
            # 注意：HyperOS 上微信 8.0.81 对无障碍隐藏了节点树（rootInActiveWindow 只有一个全空壳节点：
            # childCount=0 / depth=0 / 宽高 0），所以不能写 [id="android:id/content"] 这类普通选择器，
            # 直接匹配这个空壳根节点即可（配合 activityIds 限定只在视频号页面触发）。
            {"key": 11, "action": "back",
             "activityIds": WX_FINDER_ACTIVITIES,
             "matches": ['[childCount=0][depth=0]']},
        ],
    },
]

sub = {
    "id": 2026122701,
    "name": "GKD 自律规则：抖音精选 / 小红书 / B站 / 微信视频号",
    "version": 13,
    "author": "houliabc",
    "supportUri": "https://github.com/houliabc/gkd-focus-rules",
    "globalGroups": [],
    "categories": [],
    "apps": [
        {
            "id": "com.ss.android.yumme.video",
            "name": "抖音精选",
            "groups": douyin_groups,
        },
        {
            "id": "com.xingin.xhs",
            "name": "小红书",
            "groups": xhs_groups,
        },
        {
            "id": "tv.danmaku.bili",
            "name": "B站",
            "groups": bili_groups,
        },
        {
            "id": "com.tencent.mm",
            "name": "微信（视频号自动返回）",
            "groups": wechat_groups,
        },
    ],
}

out = os.path.join(ROOT, "gkd.json")
with open(out, "w", encoding="utf-8") as f:
    json.dump(sub, f, ensure_ascii=False, indent=2)
    f.write("\n")
print(out, os.path.getsize(out))