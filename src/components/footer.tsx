import { Zap } from 'lucide-react';

const footerLinks = {
  产品: ['功能特性', '定价方案', '更新日志', '路线图', 'API 文档'],
  资源: ['帮助中心', '博客', '教程', '社区论坛', '案例研究'],
  公司: ['关于我们', '加入团队', '联系我们', '合作伙伴', '新闻动态'],
  法律: ['隐私政策', '服务条款', 'Cookie 政策', '安全合规'],
};

export function Footer() {
  return (
    <footer className="border-t border-border bg-card">
      <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
        <div className="py-12 lg:py-16">
          <div className="grid grid-cols-2 gap-8 md:grid-cols-5">
            {/* Brand column */}
            <div className="col-span-2 md:col-span-1">
              <a href="#" className="flex items-center gap-2 group">
                <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-primary text-primary-foreground transition-transform group-hover:scale-110">
                  <Zap className="h-5 w-5" />
                </div>
                <span className="text-lg font-bold text-foreground">NovaPulse</span>
              </a>
              <p className="mt-4 text-sm text-muted-foreground leading-relaxed">
                AI 驱动的智能数据分析平台，帮助企业从数据中获取洞察，驱动增长。
              </p>
            </div>

            {/* Link columns */}
            {Object.entries(footerLinks).map(([category, links]) => (
              <div key={category}>
                <h3 className="text-sm font-semibold text-foreground">
                  {category}
                </h3>
                <ul className="mt-4 space-y-3">
                  {links.map((link) => (
                    <li key={link}>
                      <a
                        href="#"
                        className="text-sm text-muted-foreground transition-colors hover:text-foreground"
                      >
                        {link}
                      </a>
                    </li>
                  ))}
                </ul>
              </div>
            ))}
          </div>
        </div>

        {/* Bottom bar */}
        <div className="border-t border-border py-6 flex flex-col sm:flex-row items-center justify-between gap-4">
          <p className="text-sm text-muted-foreground">
            &copy; 2025 NovaPulse. 保留所有权利。
          </p>
          <div className="flex items-center gap-6">
            {['微博', 'Twitter', 'GitHub', 'LinkedIn'].map((social) => (
              <a
                key={social}
                href="#"
                className="text-sm text-muted-foreground transition-colors hover:text-foreground"
              >
                {social}
              </a>
            ))}
          </div>
        </div>
      </div>
    </footer>
  );
}
