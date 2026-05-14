import {
  Brain,
  BarChart3,
  Shield,
  Zap,
  Globe,
  Layers,
} from 'lucide-react';

const features = [
  {
    icon: Brain,
    title: 'AI 智能分析',
    description:
      '基于深度学习模型，自动识别数据趋势和异常，生成自然语言分析报告，让数据解读更直观。',
  },
  {
    icon: BarChart3,
    title: '实时数据可视化',
    description:
      '支持数十种图表类型，拖拽式仪表盘构建，数据变化实时刷新，让团队协同更高效。',
  },
  {
    icon: Shield,
    title: '企业级安全',
    description:
      'SOC 2 Type II 认证，端到端数据加密，细粒度权限控制，确保您的数据资产安全无忧。',
  },
  {
    icon: Zap,
    title: '毫秒级响应',
    description:
      '自研高性能查询引擎，PB 级数据毫秒响应，比传统 BI 工具快 10 倍以上。',
  },
  {
    icon: Globe,
    title: '多源数据接入',
    description:
      '一站式连接 200+ 数据源，包括数据库、SaaS 服务、文件和 API，零代码快速集成。',
  },
  {
    icon: Layers,
    title: '灵活扩展',
    description:
      '开放 API 和插件生态，支持自定义数据处理管道和可视化组件，满足个性化需求。',
  },
];

export function Features() {
  return (
    <section id="features" className="py-20 sm:py-28">
      <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
        {/* Section Header */}
        <div className="mx-auto max-w-2xl text-center">
          <p className="text-sm font-semibold text-primary tracking-wide uppercase">
            核心功能
          </p>
          <h2 className="mt-2 text-3xl font-bold tracking-tight text-foreground sm:text-4xl">
            为什么选择 NovaPulse
          </h2>
          <p className="mt-4 text-lg text-muted-foreground">
            重新定义数据分析体验，让每一个团队成员都能成为数据驱动者。
          </p>
        </div>

        {/* Features Grid */}
        <div className="mt-16 grid grid-cols-1 gap-8 sm:grid-cols-2 lg:grid-cols-3">
          {features.map((feature) => (
            <div
              key={feature.title}
              className="group relative rounded-2xl border border-border bg-card p-8 transition-all duration-300 hover:shadow-lg hover:shadow-primary/5 hover:border-primary/20 hover:-translate-y-1"
            >
              <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-primary/10 text-primary transition-colors group-hover:bg-primary group-hover:text-primary-foreground">
                <feature.icon className="h-6 w-6" />
              </div>
              <h3 className="mt-5 text-lg font-semibold text-foreground">
                {feature.title}
              </h3>
              <p className="mt-2 text-muted-foreground leading-relaxed">
                {feature.description}
              </p>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}
