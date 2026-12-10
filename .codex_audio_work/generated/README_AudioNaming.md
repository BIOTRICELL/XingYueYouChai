# 《星跃邮差》音频资源命名与导入说明

采样规格：48 kHz、16-bit PCM、Stereo WAV。

命名规则：
- `BGM_`：可循环背景音乐。
- `MUS_Stinger_`：非循环音乐短句。
- `SFX_`：一次性或循环音效。
- `AMB_`：环境循环音。
- `_Loop`：必须在 Unity AudioSource 中勾选 Loop。
- `_01`、`_02`：同类随机变体，不表示播放顺序。

Unity导入建议：
- BGM/环境循环：Load Type 使用 Streaming 或 Compressed In Memory；勾选 Loop 的是 AudioSource，不是导入器。
- 短音效：Load Type 使用 Decompress On Load。
- UI、BGM、玩家关键反馈使用 Spatial Blend=0；场景机关与敌人按目录清单设置空间混合。
- 表格中的 RecommendedVolumeDb 是 AudioMixer 起始参考值，需要在实际场景中复听后微调。
- 本资源包为程序化原创合成素材，未使用第三方录音或受版权限制的音乐片段。
