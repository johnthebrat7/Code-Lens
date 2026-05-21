import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import rehypeHighlight from 'rehype-highlight';
import SourceCard from './SourceCard';

export default function MessageBubble({ message, activeRepo }) {
  const isUser = message.role === 'user';

  if (isUser) {
    return (
      <div className="flex justify-end">
        <div className="max-w-[80%] rounded-2xl rounded-tr-sm bg-slate-900 text-white px-4 py-2 text-sm whitespace-pre-wrap">
          {message.content}
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-2">
      <div className="max-w-[85%] rounded-2xl rounded-tl-sm bg-white border border-slate-200 px-4 py-3 text-sm">
        {message.isLoading ? (
          <div className="text-slate-400 italic flex items-center gap-2">
            <span className="w-2 h-2 rounded-full bg-slate-400 animate-pulse" />
            Thinking…
          </div>
        ) : message.error ? (
          <div className="text-red-700">
            <div className="font-semibold">Error</div>
            <div className="text-xs mt-1">{message.error.message}</div>
            {message.error.body && (
              <pre className="text-xs mt-2 overflow-auto max-h-32">
                {JSON.stringify(message.error.body, null, 2)}
              </pre>
            )}
          </div>
        ) : (
          <div className="markdown-content text-slate-800 leading-relaxed">
            <ReactMarkdown
              remarkPlugins={[remarkGfm]}
              rehypePlugins={[rehypeHighlight]}
              components={{
                p: (props) => <p className="mb-2 last:mb-0" {...props} />,
                code: ({ className, children, ...props }) => {
                  const isBlock = className && className.startsWith('language-');
                  if (isBlock) {
                    return <code className={className} {...props}>{children}</code>;
                  }
                  return (
                    <code className="bg-slate-100 text-slate-800 px-1 py-0.5 rounded text-[0.85em] font-mono" {...props}>
                      {children}
                    </code>
                  );
                },
                pre: (props) => (
                  <pre className="bg-slate-50 border border-slate-200 rounded-md p-3 overflow-auto my-2 text-xs" {...props} />
                ),
                a: (props) => (
                  <a className="text-blue-600 hover:underline" target="_blank" rel="noopener noreferrer" {...props} />
                ),
                ul: (props) => <ul className="list-disc ml-5 my-1 space-y-0.5" {...props} />,
                ol: (props) => <ol className="list-decimal ml-5 my-1 space-y-0.5" {...props} />,
                h1: (props) => <h1 className="font-bold text-base mt-3 mb-1" {...props} />,
                h2: (props) => <h2 className="font-bold text-sm mt-3 mb-1" {...props} />,
                h3: (props) => <h3 className="font-bold text-sm mt-2 mb-1" {...props} />,
                strong: (props) => <strong className="font-semibold" {...props} />,
                em: (props) => <em className="italic" {...props} />,
                blockquote: (props) => (
                  <blockquote className="border-l-2 border-slate-300 pl-3 italic text-slate-600 my-2" {...props} />
                ),
              }}
            >
              {message.content}
            </ReactMarkdown>
          </div>
        )}

        {typeof message.latencyMs === 'number' && (
          <div className="text-xs text-slate-400 mt-2 pt-2 border-t border-slate-100">
            {(message.latencyMs / 1000).toFixed(1)}s · {message.sources?.length ?? 0} sources
          </div>
        )}
      </div>

      {message.sources && message.sources.length > 0 && (
        <div className="space-y-2 max-w-[85%]">
          {message.sources.map((source, i) => (
            <SourceCard
              key={i}
              source={source}
              repoUrl={activeRepo?.repo_url}
              branch={activeRepo?.branch}
            />
          ))}
        </div>
      )}
    </div>
  );
}