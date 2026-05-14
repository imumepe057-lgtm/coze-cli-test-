'use client';

import { useEffect, useRef, useState } from 'react';

const stats = [
  { value: 10000, suffix: '+', label: '企业客户' },
  { value: 50, suffix: '亿+', label: '每日处理数据行' },
  { value: 99.9, suffix: '%', label: '平台可用性' },
  { value: 10, suffix: '倍', label: '分析速度提升' },
];

function AnimatedNumber({ target, suffix, duration = 2000 }: { target: number; suffix: string; duration?: number }) {
  const [current, setCurrent] = useState(0);
  const [hasAnimated, setHasAnimated] = useState(false);
  const ref = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const observer = new IntersectionObserver(
      ([entry]) => {
        if (entry.isIntersecting && !hasAnimated) {
          setHasAnimated(true);
          const startTime = performance.now();
          const animate = (now: number) => {
            const elapsed = now - startTime;
            const progress = Math.min(elapsed / duration, 1);
            const eased = 1 - Math.pow(1 - progress, 3);
            setCurrent(target * eased);
            if (progress < 1) {
              requestAnimationFrame(animate);
            }
          };
          requestAnimationFrame(animate);
        }
      },
      { threshold: 0.3 }
    );
    if (ref.current) observer.observe(ref.current);
    return () => observer.disconnect();
  }, [target, duration, hasAnimated]);

  const display = target >= 1000 && Number.isInteger(target)
    ? Math.floor(current).toLocaleString()
    : current % 1 === 0
      ? Math.floor(current).toLocaleString()
      : current.toFixed(1);

  return (
    <div ref={ref}>
      <span className="text-4xl font-bold tracking-tight text-foreground sm:text-5xl">
        {display}
        {suffix}
      </span>
    </div>
  );
}

export function Stats() {
  return (
    <section className="py-20 sm:py-24">
      <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
        <div className="relative rounded-3xl bg-gradient-to-br from-primary via-primary/90 to-purple-600 px-8 py-16 sm:px-16 sm:py-20">
          {/* Decorative circles */}
          <div className="absolute top-0 right-0 w-64 h-64 bg-white/5 rounded-full -translate-y-1/2 translate-x-1/3" />
          <div className="absolute bottom-0 left-0 w-48 h-48 bg-white/5 rounded-full translate-y-1/3 -translate-x-1/4" />

          <div className="relative grid grid-cols-2 gap-8 lg:grid-cols-4 lg:gap-12">
            {stats.map((stat) => (
              <div key={stat.label} className="text-center">
                <AnimatedNumber target={stat.value} suffix={stat.suffix} />
                <p className="mt-2 text-sm font-medium text-primary-foreground/80">
                  {stat.label}
                </p>
              </div>
            ))}
          </div>
        </div>
      </div>
    </section>
  );
}
