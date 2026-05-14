import { Button } from '@/components/ui/button';
import { Check } from 'lucide-react';

const plans = [
  {
    name: '入门版',
    description: '适合个人和小团队起步',
    price: '0',
    period: '永久免费',
    highlight: false,
    features: [
      '最多 3 个数据源',
      '基础可视化图表',
      '7 天数据保留',
      '社区支持',
      '每日 100 次 AI 查询',
    ],
    cta: '免费开始',
    ctaVariant: 'outline' as const,
  },
  {
    name: '专业版',
    description: '适合成长型团队',
    price: '299',
    period: '/月/人',
    highlight: true,
    features: [
      '无限数据源',
      '高级可视化 & 仪表盘',
      '1 年数据保留',
      '优先技术支持',
      '无限 AI 查询',
      '团队协作功能',
      '自定义报表',
    ],
    cta: '立即升级',
    ctaVariant: 'default' as const,
  },
  {
    name: '企业版',
    description: '适合大型组织',
    price: '定制',
    period: '',
    highlight: false,
    features: [
      '专业版全部功能',
      '无限数据保留',
      '专属客户成功经理',
      '私有化部署选项',
      'SSO & SAML 集成',
      'SLA 保障 99.99%',
      '定制化开发',
    ],
    cta: '联系销售',
    ctaVariant: 'outline' as const,
  },
];

export function Pricing() {
  return (
    <section id="pricing" className="py-20 sm:py-28">
      <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
        {/* Section Header */}
        <div className="mx-auto max-w-2xl text-center">
          <p className="text-sm font-semibold text-primary tracking-wide uppercase">
            定价方案
          </p>
          <h2 className="mt-2 text-3xl font-bold tracking-tight text-foreground sm:text-4xl">
            选择适合您的方案
          </h2>
          <p className="mt-4 text-lg text-muted-foreground">
            灵活的定价策略，随您的业务增长而扩展
          </p>
        </div>

        {/* Pricing Cards */}
        <div className="mt-16 grid grid-cols-1 gap-8 md:grid-cols-3 items-start">
          {plans.map((plan) => (
            <div
              key={plan.name}
              className={`relative rounded-2xl border p-8 transition-all duration-300 hover:shadow-lg ${
                plan.highlight
                  ? 'border-primary bg-card shadow-lg shadow-primary/10 scale-105'
                  : 'border-border bg-card hover:shadow-primary/5'
              }`}
            >
              {plan.highlight && (
                <div className="absolute -top-3 left-1/2 -translate-x-1/2">
                  <span className="inline-flex items-center rounded-full bg-primary px-4 py-1 text-xs font-semibold text-primary-foreground">
                    最受欢迎
                  </span>
                </div>
              )}

              <div className="text-center">
                <h3 className="text-lg font-semibold text-foreground">
                  {plan.name}
                </h3>
                <p className="mt-1 text-sm text-muted-foreground">
                  {plan.description}
                </p>
                <div className="mt-6">
                  <span className="text-4xl font-bold tracking-tight text-foreground">
                    ¥{plan.price}
                  </span>
                  {plan.period && (
                    <span className="text-sm text-muted-foreground ml-1">
                      {plan.period}
                    </span>
                  )}
                </div>
              </div>

              <ul className="mt-8 space-y-3">
                {plan.features.map((feature) => (
                  <li key={feature} className="flex items-start gap-3">
                    <Check className="h-5 w-5 shrink-0 text-primary" />
                    <span className="text-sm text-muted-foreground">{feature}</span>
                  </li>
                ))}
              </ul>

              <div className="mt-8">
                <Button
                  variant={plan.ctaVariant}
                  className="w-full h-11"
                  size="lg"
                >
                  {plan.cta}
                </Button>
              </div>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}
