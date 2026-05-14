import { CheckCircle2, Sparkles, TrendingUp } from 'lucide-react';

export function ProductShowcase() {
  return (
    <section id="product" className="py-20 sm:py-28 bg-muted/30">
      <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-12 lg:gap-16 items-center">
          {/* Left - Visual */}
          <div className="relative">
            <div className="relative rounded-2xl border border-border bg-card overflow-hidden shadow-xl">
              {/* AI Analysis Interface Mock */}
              <div className="p-6 space-y-4">
                <div className="flex items-center gap-2 mb-4">
                  <Sparkles className="h-5 w-5 text-primary" />
                  <span className="text-sm font-semibold text-primary">AI 分析助手</span>
                </div>
                <div className="space-y-3">
                  <div className="rounded-xl bg-primary/5 border border-primary/10 p-4">
                    <p className="text-sm text-foreground">
                      上月销售额环比增长 <span className="text-primary font-bold">23.5%</span>，
                      主要增长来源为华东区域的新客户转化。
                    </p>
                  </div>
                  <div className="rounded-xl bg-muted p-4">
                    <p className="text-sm text-muted-foreground">
                      本周用户活跃度较上周下降 8%，建议关注移动端体验优化。
                    </p>
                  </div>
                  <div className="rounded-xl bg-primary/5 border border-primary/10 p-4">
                    <p className="text-sm text-foreground">
                      检测到 3 个数据异常点，已自动标注并生成预警报告。
                    </p>
                  </div>
                </div>
                <div className="flex items-center gap-2 pt-2">
                  <div className="flex-1 h-10 rounded-lg border border-border bg-background px-3 flex items-center">
                    <span className="text-sm text-muted-foreground">
                      输入您的问题，AI 将即时分析...
                    </span>
                  </div>
                  <div className="h-10 w-10 rounded-lg bg-primary flex items-center justify-center">
                    <Sparkles className="h-4 w-4 text-primary-foreground" />
                  </div>
                </div>
              </div>
            </div>
            {/* Decorative */}
            <div className="absolute -z-10 top-4 left-4 right-4 bottom-4 rounded-2xl bg-primary/5 blur-xl" />
          </div>

          {/* Right - Content */}
          <div className="space-y-8">
            <div>
              <p className="text-sm font-semibold text-primary tracking-wide uppercase">
                产品亮点
              </p>
              <h2 className="mt-2 text-3xl font-bold tracking-tight text-foreground sm:text-4xl">
                AI 助手，让数据开口说话
              </h2>
              <p className="mt-4 text-lg text-muted-foreground leading-relaxed">
                不再需要复杂的 SQL 查询或等待数据团队排期。
                NovaPulse AI 助手理解自然语言，即时为您生成深度分析。
              </p>
            </div>

            <div className="space-y-5">
              {[
                {
                  icon: Sparkles,
                  title: '自然语言交互',
                  desc: '用日常语言提问，AI 自动理解意图并生成对应分析。',
                },
                {
                  icon: TrendingUp,
                  title: '趋势预测',
                  desc: '基于历史数据自动预测未来趋势，提前布局业务策略。',
                },
                {
                  icon: CheckCircle2,
                  title: '异常自动检测',
                  desc: '7×24 小时监控数据异常，第一时间推送预警通知。',
                },
              ].map((item) => (
                <div key={item.title} className="flex gap-4">
                  <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-primary/10 text-primary">
                    <item.icon className="h-5 w-5" />
                  </div>
                  <div>
                    <h3 className="font-semibold text-foreground">{item.title}</h3>
                    <p className="mt-1 text-sm text-muted-foreground">{item.desc}</p>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}
