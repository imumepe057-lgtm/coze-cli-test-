import { Button } from '@/components/ui/button';
import { ArrowRight, Play } from 'lucide-react';

export function Hero() {
  return (
    <section className="relative overflow-hidden pt-32 pb-20 sm:pt-40 sm:pb-32">
      {/* Background gradient */}
      <div className="absolute inset-0 -z-10">
        <div className="absolute top-0 left-1/2 -translate-x-1/2 w-[800px] h-[600px] bg-primary/10 rounded-full blur-3xl" />
        <div className="absolute top-40 right-0 w-[400px] h-[400px] bg-purple-500/10 rounded-full blur-3xl" />
        <div className="absolute top-60 left-0 w-[300px] h-[300px] bg-cyan-500/10 rounded-full blur-3xl" />
      </div>

      <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
        <div className="flex flex-col items-center text-center">
          {/* Badge */}
          <div className="mb-6 inline-flex items-center gap-2 rounded-full border border-primary/20 bg-primary/5 px-4 py-1.5 text-sm text-primary">
            <span className="relative flex h-2 w-2">
              <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-primary opacity-75" />
              <span className="relative inline-flex rounded-full h-2 w-2 bg-primary" />
            </span>
            全新 3.0 版本已发布
          </div>

          {/* Headline */}
          <h1 className="max-w-4xl text-4xl font-bold tracking-tight text-foreground sm:text-5xl lg:text-6xl">
            AI 驱动的
            <span className="bg-gradient-to-r from-primary via-purple-500 to-cyan-500 bg-clip-text text-transparent">
              智能数据分析
            </span>
            平台
          </h1>

          {/* Subtitle */}
          <p className="mt-6 max-w-2xl text-lg text-muted-foreground sm:text-xl">
            NovaPulse 利用前沿 AI 技术，帮助您从海量数据中即时提取关键洞察，
            让数据驱动决策不再是口号，而是日常。
          </p>

          {/* CTA Buttons */}
          <div className="mt-10 flex flex-col sm:flex-row items-center gap-4">
            <Button size="lg" className="gap-2 text-base px-8 h-12">
              免费开始使用
              <ArrowRight className="h-4 w-4" />
            </Button>
            <Button
              variant="outline"
              size="lg"
              className="gap-2 text-base px-8 h-12"
            >
              <Play className="h-4 w-4" />
              观看演示
            </Button>
          </div>

          {/* Trust indicators */}
          <p className="mt-8 text-sm text-muted-foreground">
            无需信用卡 &middot; 免费试用 14 天 &middot; 随时取消
          </p>

          {/* Hero Visual - Dashboard Mockup */}
          <div className="mt-16 w-full max-w-5xl">
            <div className="relative rounded-xl border border-border bg-card p-2 shadow-2xl shadow-primary/5">
              <div className="rounded-lg bg-gradient-to-br from-muted/50 to-muted overflow-hidden">
                {/* Mock dashboard */}
                <div className="p-6 space-y-4">
                  {/* Top bar */}
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-3">
                      <div className="h-3 w-3 rounded-full bg-red-400" />
                      <div className="h-3 w-3 rounded-full bg-yellow-400" />
                      <div className="h-3 w-3 rounded-full bg-green-400" />
                    </div>
                    <div className="h-6 w-48 rounded bg-muted-foreground/10" />
                    <div className="flex gap-2">
                      <div className="h-6 w-16 rounded bg-primary/20" />
                      <div className="h-6 w-16 rounded bg-muted-foreground/10" />
                    </div>
                  </div>
                  {/* Chart area */}
                  <div className="grid grid-cols-4 gap-4">
                    <div className="col-span-1 space-y-3">
                      {[1, 2, 3, 4].map((i) => (
                        <div
                          key={i}
                          className="h-20 rounded-lg bg-gradient-to-br from-primary/5 to-primary/10 border border-primary/10 p-3"
                        >
                          <div className="h-2 w-12 rounded bg-muted-foreground/20 mb-2" />
                          <div className="h-5 w-16 rounded bg-primary/30" />
                        </div>
                      ))}
                    </div>
                    <div className="col-span-2 rounded-lg border border-border bg-card p-4 space-y-3">
                      <div className="flex justify-between items-center">
                        <div className="h-3 w-24 rounded bg-muted-foreground/20" />
                        <div className="h-6 w-20 rounded bg-primary/20" />
                      </div>
                      {/* Chart bars */}
                      <div className="flex items-end gap-2 h-32 pt-4">
                        {[40, 65, 45, 80, 55, 90, 70, 85, 60, 95, 75, 88].map(
                          (h, i) => (
                            <div
                              key={i}
                              className="flex-1 rounded-t bg-gradient-to-t from-primary to-primary/60"
                              style={{ height: `${h}%` }}
                            />
                          )
                        )}
                      </div>
                    </div>
                    <div className="col-span-1 rounded-lg border border-border bg-card p-4 space-y-3">
                      <div className="h-3 w-16 rounded bg-muted-foreground/20" />
                      <div className="flex items-center justify-center h-32">
                        <div className="h-28 w-28 rounded-full border-8 border-primary/30 border-t-primary" />
                      </div>
                      <div className="space-y-2">
                        {[1, 2, 3].map((i) => (
                          <div key={i} className="flex items-center gap-2">
                            <div className="h-2 w-2 rounded-full bg-primary" />
                            <div className="h-2 flex-1 rounded bg-muted-foreground/10" />
                          </div>
                        ))}
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}
