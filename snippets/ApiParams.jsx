/**
 * Param - Stripe-style parameter documentation
 * 
 * Usage:
 * <Param name="amount" type="integer" required>
 *   Amount in cents to charge.
 * </Param>
 */
export function Param({ name, type, required, optional, children }) {
    return (
        <div className="py-4 border-b border-gray-200 dark:border-gray-700 last:border-b-0">
            <div className="flex items-baseline gap-2 mb-2">
                <code className="font-mono font-semibold text-gray-900 dark:text-white">
                    {name}
                </code>
                {type && (
                    <span className="text-sm text-gray-500 dark:text-gray-400">
                        {type}
                    </span>
                )}
                {required && (
                    <span className="text-xs font-medium text-orange-600 dark:text-orange-500">
                        Required
                    </span>
                )}
                {optional && (
                    <span className="text-xs text-gray-400">
                        optional
                    </span>
                )}
            </div>
            <div className="text-sm text-gray-600 dark:text-gray-300 leading-relaxed">
                {children}
            </div>
        </div>
    );
}

/**
 * ParamGroup - Container for multiple params
 */
export function ParamGroup({ title, children }) {
    return (
        <div className="mt-6">
            {title && (
                <h4 className="text-sm font-semibold uppercase tracking-wide text-gray-500 dark:text-gray-400 mb-4">
                    {title}
                </h4>
            )}
            <div className="divide-y divide-gray-200 dark:divide-gray-700">
                {children}
            </div>
        </div>
    );
}

/**
 * Attribute - Stripe-style response attribute
 */
export function Attribute({ name, type, children, expandable }) {
    // Using native details/summary for expansion to avoid React dependency issues
    if (expandable) {
        return (
            <div className="py-3 border-b border-gray-100 dark:border-gray-800 last:border-b-0">
                <details className="group">
                    <summary className="flex items-baseline gap-2 cursor-pointer list-none">
                        <code className="font-mono text-sm font-medium text-gray-900 dark:text-white">
                            {name}
                        </code>
                        {type && (
                            <span className="text-xs text-gray-500 dark:text-gray-400">
                                {type}
                            </span>
                        )}
                        <span className="text-xs text-blue-600 hover:text-blue-700 ml-auto group-open:hidden">
                            Show child attributes
                        </span>
                        <span className="text-xs text-blue-600 hover:text-blue-700 ml-auto hidden group-open:block">
                            Hide child attributes
                        </span>
                    </summary>
                    <div className="text-sm text-gray-600 dark:text-gray-300 mt-2 pl-4 border-l-2 border-gray-100 dark:border-gray-800">
                        {children}
                    </div>
                </details>
            </div>
        );
    }

    return (
        <div className="py-3 border-b border-gray-100 dark:border-gray-800 last:border-b-0">
            <div className="flex items-baseline gap-2">
                <code className="font-mono text-sm font-medium text-gray-900 dark:text-white">
                    {name}
                </code>
                {type && (
                    <span className="text-xs text-gray-500 dark:text-gray-400">
                        {type}
                    </span>
                )}
            </div>
            <div className="text-sm text-gray-600 dark:text-gray-300 mt-1">
                {children}
            </div>
        </div>
    );
}

export default { Param, ParamGroup, Attribute };
