import { Avatar, AvatarFallback } from '@/components/ui/avatar';
import { Star } from 'lucide-react';

const testimonials = [
  {
    name: '张明远',
    role: '数据总监',
    company: '星辰科技',
    avatar: '张',
    content:
      'NovaPulse 彻底改变了我们的数据分析流程。过去需要一周才能完成的报告，现在几分钟就能生成。AI 助手的洞察质量令人惊叹。',
    rating: 5,
  },
  {
    name: '李思琪',
    role: '产品副总裁',
    company: '云帆集团',
    avatar: '李',
    content:
      '我们团队从传统 BI 工具迁移到 NovaPulse 后，数据分析效率提升了 5 倍。尤其是自然语言查询功能，让非技术同事也能自主获取数据洞察。',
    rating: 5,
  },
  {
    name: '王浩然',
    role: 'CTO',
    company: '领航者网络',
    avatar: '王',
    content:
      '作为技术负责人，我最看重的是安全性和扩展性。NovaPulse 的企业级安全架构和开放 API 让我们完全放心，数据集成也变得前所未有地简单。',
    rating: 5,
  },
];

export function Testimonials() {
  return (
    <section id="testimonials" className="py-20 sm:py-28 bg-muted/30">
      <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
        {/* Section Header */}
        <div className="mx-auto max-w-2xl text-center">
          <p className="text-sm font-semibold text-primary tracking-wide uppercase">
            客户评价
          </p>
          <h2 className="mt-2 text-3xl font-bold tracking-tight text-foreground sm:text-4xl">
            深受万千企业信赖
          </h2>
          <p className="mt-4 text-lg text-muted-foreground">
            听听我们的客户怎么说
          </p>
        </div>

        {/* Testimonials Grid */}
        <div className="mt-16 grid grid-cols-1 gap-8 md:grid-cols-3">
          {testimonials.map((testimonial) => (
            <div
              key={testimonial.name}
              className="flex flex-col rounded-2xl border border-border bg-card p-8 transition-all duration-300 hover:shadow-lg hover:shadow-primary/5 hover:border-primary/20"
            >
              {/* Stars */}
              <div className="flex gap-1">
                {Array.from({ length: testimonial.rating }).map((_, i) => (
                  <Star
                    key={i}
                    className="h-4 w-4 fill-yellow-400 text-yellow-400"
                  />
                ))}
              </div>

              {/* Content */}
              <blockquote className="mt-4 flex-1 text-muted-foreground leading-relaxed">
                &ldquo;{testimonial.content}&rdquo;
              </blockquote>

              {/* Author */}
              <div className="mt-6 flex items-center gap-3">
                <Avatar className="h-10 w-10 border-2 border-primary/20">
                  <AvatarFallback className="bg-primary/10 text-primary text-sm font-semibold">
                    {testimonial.avatar}
                  </AvatarFallback>
                </Avatar>
                <div>
                  <p className="text-sm font-semibold text-foreground">
                    {testimonial.name}
                  </p>
                  <p className="text-xs text-muted-foreground">
                    {testimonial.role}，{testimonial.company}
                  </p>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}
