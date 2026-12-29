# -*- coding: utf-8 -*-
"""生成 GKD 规范化订阅文件 gkd.json（抖音精选精简规则 v4）。"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "gkd.json"

sub = {
    "id": 2026122701,
    "name": "抖音精选-只留消息和我",
    "version": 4,
    "author": "houliabc",
    "supportUri": "https://github.com/houliabc/gkd-douyin-minimal",
    "globalGroups": [],
    "categories": [],
    "apps": [
        {
            "id": "com.ss.android.yumme.video",
            "name": "抖音精选",
            "groups": [
                {
                    "key": 8,
                    "name": "启动后快速进入「我」(事件节点起查)",
                    "desc": "冷启动时从事件节点直接查底部「我」，减少等待首屏动画的时间",
                    "matchTime": 20000,
                    "actionMaximum": 1,
                    "resetMatch": "app",
                    "activityIds": ["com.ss.android.ugc.aweme.main.MainActivity"],
                    "rules": [
                        {"key": 0, "action": "click", "matches": ['[text="我"][vid="qyk"]']},
                    ],
                },
                {
                    "key": 1,
                    "name": "启动后自动进入「我」",
                    "desc": "每次进入抖音精选，自动点击底部「我」",
                    "matchTime": 20000,
                    "actionMaximum": 1,
                    "resetMatch": "app",
                    "matchRoot": True,
                    "rules": [
                        {"key": 0, "action": "click", "matches": ['[text="我"][vid="qyk"]']},
                    ],
                },
                {
                    "key": 2,
                    "name": "「首页」自动弹回「我」",
                    "desc": "停留在首页时，自动点击底部「我」",
                    "resetMatch": "app",
                    "matchRoot": True,
                    "rules": [
                        {
                            "key": 0,
                            "action": "click",
                            "matches": ['[vid="usg"]', '[text="我"][vid="qyk"]'],
                        },
                    ],
                },
                {
                    "key": 3,
                    "name": "「AI」页自动弹回「我」",
                    "desc": "进入 AI 抖音 页后，自动点击底部「我」",
                    "resetMatch": "app",
                    "matchRoot": True,
                    "rules": [
                        {
                            "key": 0,
                            "action": "click",
                            "matches": ['[text="AI 抖音"]', '[text="我"][vid="qyk"]'],
                        },
                    ],
                },
                {
                    "key": 4,
                    "name": "拍摄页自动返回",
                    "desc": "点击底部「+」进入拍摄页后，自动按返回键",
                    "resetMatch": "app",
                    "matchRoot": True,
                    "activityIds": [
                        "com.ss.android.ugc.aweme.shortvideo.ui.VideoRecordNewActivity"
                    ],
                    "rules": [
                        {
                            "key": 0,
                            "action": "back",
                            "matches": ['[text="开直播" || text="选择音乐"]'],
                        },
                    ],
                },
                {
                    "key": 5,
                    "name": "视频/直播播放页自动返回",
                    "desc": "进入视频详情/播放页后，自动按返回键",
                    "resetMatch": "app",
                    "matchRoot": True,
                    "activityIds": [
                        "com.ss.android.ugc.aweme.detail.ui.DetailActivity"
                    ],
                    "rules": [
                        {
                            "key": 0,
                            "action": "back",
                            "matches": ['[id="android:id/content"]'],
                        },
                    ],
                },
                {
                    "key": 7,
                    "name": "拍摄页权限弹窗自动取消",
                    "desc": "拍摄页弹出「存储空间权限」对话框时，自动点「取消」，随后由上一个规则返回",
                    "resetMatch": "app",
                    "matchRoot": True,
                    "activityIds": [
                        "com.ss.android.ugc.aweme.shortvideo.ui.VideoRecordNewActivity"
                    ],
                    "rules": [
                        {"key": 0, "action": "click", "matches": ['[text="取消"]']},
                    ],
                },
                {
                    "key": 6,
                    "name": "其他二级页面自动返回",
                    "desc": "观看历史/商城/活动等 H5 页、我的主页等二级页面，自动按返回键",
                    "resetMatch": "app",
                    "matchRoot": True,
                    "activityIds": [
                        "com.bytedance.android.anniex.container.AnnieXHostActivity",
                        "com.ss.android.ugc.aweme.profile.ui.UserProfileActivity",
                    ],
                    "rules": [
                        {
                            "key": 0,
                            "action": "back",
                            "matches": ['[id="android:id/content"]'],
                        },
                    ],
                },
            ],
        },
    ],
}

OUT.write_text(
    json.dumps(sub, ensure_ascii=False, indent=2) + "\n",
    encoding="utf-8",
)
print(f"generated {OUT} ({OUT.stat().st_size} bytes)")