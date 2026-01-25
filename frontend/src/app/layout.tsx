'use client';

import type { Metadata } from 'next';
import './globals.css';
import FloatingChatbot from '@/components/FloatingChatbot';

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body>
        {children}
        <FloatingChatbot />
      </body>
    </html>
  );
}
