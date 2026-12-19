# 数据与证据规范

## 获取与整合
- 先锁定平台、账号名/唯一ID或主页、研究周期、采集时点。跨平台账号身份须有可靠关联证据。对同名账号无法辨认时询问。
- 识别输入字段，保留源文件名、表/行、原文、URL、采集时间和原始值；将不同语言、中文单位及字段名映射到标准字段。原表只读。每个新增公开事实记录来源和访问日期；搜索结果摘要不是充分证据，尽可能打开原页面。
- 记录搜索/采集的范围和选择偏差：最近N条、搜索命中、置顶页、抽样、被隐藏/删除内容未知。分页有访问边界时停止并注明；不要宣称全量。
- 飞书：仅使用当前已授权并可用的连接器、用户授权的可见客户端或用户提供导出；无须要求凭证、密码、登录令牌。CSV/Excel/文本兼容；实际字段名映射后再分析，不强制使用统一输入格式。外部资料是补充，不覆盖原始值。
- 区分确切数字、平台缩写（如1.2万）、区间、未知、0和不适用。缩写仅在明确单位时转换为近似数，保留原值和近似标记，精确计算解释误差。跨时点冲突保留各快照；同口径同时间冲突并列，核验后说明采信理由。
- 同一平台账号内容用内容ID或稳定链接去重；同一内容多期快照须保留时间维度，不可相加。无法识别重复时标明。去除无关个人资料。评论引用尽量匿名，避免泄露个人身份与联系方式。

## 建议数据结构（按需采用）
accounts: account_id, platform, name, profile_url, stated_positioning, followers, post_count, observed_at, source_id
content: post_id, account_id, platform, url, published_at, observed_at, format, topic, title, text_or_transcript, duration_seconds, views, impressions, likes, saves, comments, shares, paid_or_organic_status, source_id
feedback: feedback_id, post_id, anonymized_text, observed_at, intent_label, source_id
products: product_id, account_id, name, product_type, price, currency, price_basis, sales_count, sales_definition, period, source_id
sources: source_id, source_type, origin, title, retrieved_at, data_period, raw_excerpt_or_location, verification_status, limitations
findings: finding_id, claim, claim_type, source_ids, sample_size, comparison_basis, confidence, alternatives, boundary, validation_needed
experiments: experiment_id, finding_id, hypothesis, action, comparison, metric, denominator, observation_window, cost_limit, decision_rule, result_status

## 结论类型和证据
- F 可核验事实：直接观察、官方页面/原始资料；创作者自述只能证明其说过，不自动证明业绩。
- M 计算结果：定义公式、分母、样本量、时间、原始行及近似误差。
- I 研究推断：证据支持的解释，列出可替代解释和可信度（高/中/低，注明理由）。
- H 待验证假设：仅作后续调查，不能写作事实。
- U 未知：缺失、冲突或不适用，解释影响。
- R 建议：从上述证据引出，注明适用条件；不暗示已经产生效果。

来源可靠性按具体主张评估：直接原始记录、独立且可核实的来源、自述/营销宣传、转述或未验证资料。独立来源的交叉验证能提高可信度；大量转载不等于独立证据。每个关键结论至少关联源ID、表行或实际网页链接。不要用置信分数伪装精确概率。

## 数据覆盖输出
列出资料类型、来源、采集范围/时点、可用数/分母、状态（完整/部分/缺失/冲突/不适用）、可回答问题与限制。完整只指声明的范围，例如近30条，不是账号所有历史。只有在关键证据可支持进一步研究时才扩大采集。
