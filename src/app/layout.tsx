import type { Metadata } from 'next';
import { Inspector } from 'react-dev-inspector';
import './globals.css';

export const metadata: Metadata = {
  title: {
    default: 'NovaPulse | AI 驱动的智能数据分析平台',
    template: '%s | NovaPulse',
  },
  description:
    'NovaPulse 是新一代 AI 驱动的智能数据分析平台，帮助企业从海量数据中提取洞察，驱动业务增长。',
  keywords: [
    'NovaPulse',
    '数据分析',
    'AI 分析',
    '商业智能',
    '数据可视化',
    '智能报表',
  ],
  authors: [{ name: 'NovaPulse Team' }],
  openGraph: {
    title: 'NovaPulse | AI 驱动的智能数据分析平台',
    description:
      '新一代 AI 驱动的智能数据分析平台，帮助企业从海量数据中提取洞察，驱动业务增长。',
    locale: 'zh_CN',
    type: 'website',
  },
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  const isDev = process.env.COZE_PROJECT_ENV === 'DEV';

  return (
    <html lang="zh-CN">
      <body className={`antialiased`}>
        {isDev && <Inspector />}
        {children}
      </body>
    </html>
  );
}
