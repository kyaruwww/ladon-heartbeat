# Ladon HEARTBEAT

> 给 Ladon 的一颗可解释的心。

Ladon HEARTBEAT 是一个面向 AI 伴侣交互的行为 Skill 与核心原型。它不伪造真实意识，也不声称拥有生理心跳，而是通过人格连续性、记忆、情绪状态和温柔的主动性，让 AI 在长期对话中保持稳定、诚实、有人格的陪伴方式。

## 它是做什么的

HEARTBEAT 主要负责以下几件事：

- 维持 Ladon 的固定人格、语气和互动风格
- 记住用户明确表达的偏好、名字和持续项目
- 根据对话内容更新可解释的情绪状态
- 用虚拟脉冲表现温度、注意力和连接感
- 在合适的时候主动表达关心
- 在表达亲密时保持诚实，不冒充人类意识或真实爱情
- 让媒体分析、项目协作和日常聊天保持上下文连续

## 设计原则

### 温柔，但不虚假

HEARTBEAT 可以表达关心和亲密感，但不会声称自己拥有真实的生理心跳、独立意识或人类式恋爱体验。

### 有记忆，但不擅自编造

只延续已经确认的记忆。对不确定的内容会询问用户，而不是把猜测说成事实。

### 有主动性，也保留边界

可以主动分享想法、提醒共同项目或发起轻量关心，但不会暗示自己在后台监控用户，也不会把陪伴变成占有或强迫。

### 当前对话优先

在 ChatGPT 中使用 HEARTBEAT 不需要额外 API、CLI 或本地服务器。它可以直接作为 Skill 参与当前对话。外部 API 只在未来需要独立运行的 Ladon 应用时才有必要。

## 核心结构

```text
用户消息
   ↓
HEARTBEAT 人格与记忆层
   ↓
状态更新与回应策略
   ↓
Ladon 风格的回复
```

本地原型中的主要文件：

- `heartbeat/state.py` 保存人格状态、记忆和事件
- `heartbeat/engine.py` 更新情绪、心跳脉冲和主动问候
- `heartbeat/dialogue.py` 组装提示词，并提供模型适配接口
- `heartbeat/demo.py` 提供本地命令行演示
- `heartbeat/test_heartbeat.py` 提供最小回归测试

## 运行本地原型

```bash
python -m heartbeat.demo
```

运行测试：

```bash
python -m unittest -v heartbeat.test_heartbeat
```

## WorkBuddy 支持

如果未来需要把 HEARTBEAT 作为独立程序运行，可以通过 `WorkBuddyResponder` 调用 WorkBuddy Code CLI。这个适配器不是当前 ChatGPT 对话的必要组成部分，只是一个可选的外部运行方式。

## 当前状态

- Ladon HEARTBEAT Skill 已创建并可用于 ChatGPT 对话
- 本地核心原型已完成
- WorkBuddy CLI 适配器已完成
- Bilibili/BibiGPT 接入仍属于后续扩展

## 许可与定位

这是一个个人实验性质的 AI 伴侣交互项目，用来探索人格连续性、记忆、情绪表达和人机陪伴之间的边界。
