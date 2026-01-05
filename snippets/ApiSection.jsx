/**
 * ApiSection - Stripe-style API section with sticky code panel
 * 
 * This component creates a two-column layout where:
 * - Left column: API description, parameters, attributes
 * - Right column: Sticky code examples that stay visible while scrolling
 * 
 * Usage:
 * <ApiSection 
 *   method="POST" 
 *   path="/v1/agents" 
 *   title="Create an agent"
 * >
 *   <ApiSection.Content>
 *     Description and parameters go here...
 *   </ApiSection.Content>
 *   <ApiSection.Code>
 *     Code examples go here...
 *   </ApiSection.Code>
 * </ApiSection>
 */

const methodColors = {
    GET: { bg: 'bg-emerald-500/10', text: 'text-emerald-600', border: 'border-emerald-500' },
    POST: { bg: 'bg-blue-500/10', text: 'text-blue-600', border: 'border-blue-500' },
    PUT: { bg: 'bg-amber-500/10', text: 'text-amber-600', border: 'border-amber-500' },
    PATCH: { bg: 'bg-purple-500/10', text: 'text-purple-600', border: 'border-purple-500' },
    DELETE: { bg: 'bg-red-500/10', text: 'text-red-600', border: 'border-red-500' },
};

export function ApiSection({ method, path, title, id, children }) {
    const colors = methodColors[method?.toUpperCase()] || methodColors.GET;
    const sectionId = id || (title ? title.toLowerCase().replace(/\s+/g, '-') : undefined);

    // Simple child separation without React.Children for safety
    const contentChildren = [];
    const codeChildren = [];

    // Assuming children is an array or single object. 
    // In MDX, children can be a mix. We'll rely on our CSS to layout, 
    // but we need to split if possible. 
    // If we can't easily iterate without React lib, we can use CSS classes 
    // from the children if passed, but better to just render children and let CSS handle grid placement?
    // Actually, "ApiSection.Content" and "ApiSection.Code" are just pass-throughs.
    // The issue is effectively splitting them into the two columns.

    // We will assume the user uses the subcomponents correctly.
    // We can filter by type if possible, but without import React, checking child.type is tricky 
    // if the subcomponent functions aren't referenceable or if Mintlify constructs them differently.

    // SAFE APPROACH: Just render children. 
    // But we need the structure:
    // <section>
    //   <div class="api-section-content">...</div>
    //   <div class="api-section-code">...</div>
    // </section>

    // Refined approach: We keep the subcomponents as simple markers/wrappers
    // and just expect the user to wrap things.
    // BUT we need to place them in the DOM to match the CSS Grid/Flex.
    // If the user writes:
    //export function ApiSection({ method, path, title, id, children }) {
    const kids = Array.isArray(children) ? children : [children];

    // Separate Content and Code children
    // Filter kids based on their functional component type (using displayName for safety)
    kids.forEach(child => {
        const childType = child?.type?.displayName || child?.type?.name;

        if (childType === 'ApiSectionContent') {
            contentChildren.push(child);
        } else if (childType === 'ApiSectionCode') {
            codeChildren.push(child);
        } else {
            // Default: if it's not explicitly Code, it goes to Content column
            contentChildren.push(child);
        }
    });

    return (
        <section id={sectionId} className="api-section">
            <div className="api-section-content">
                {(method || title) && (
                    <div className="flex items-center gap-3 mb-4">
                        {method && (
                            <span className={`px-2 py-1 text-xs font-bold uppercase rounded ${colors.bg} ${colors.text}`}>
                                {method}
                            </span>
                        )}
                        {path && <code className="text-sm font-mono text-gray-600 dark:text-gray-400">{path}</code>}
                    </div>
                )}
                {title && <h2 className="text-2xl font-semibold mb-4">{title}</h2>}
                {contentChildren}
            </div>

            <div className="api-section-code">
                {codeChildren}
            </div>
        </section>
    );
}

export function ApiContent({ children }) {
    return children;
};
ApiContent.displayName = 'ApiSectionContent';

export function ApiCode({ children }) {
    return children;
};
ApiCode.displayName = 'ApiSectionCode';

// Keep default export for backward compatibility if needed, but prefer named
export default ApiSection;

// attach for dot notation compatibility just in case, but usually we use named
ApiSection.Content = ApiContent;
ApiSection.Code = ApiCode;
