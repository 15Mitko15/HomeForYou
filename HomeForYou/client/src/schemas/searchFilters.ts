// The filters use the same names in the form, the page URL and the API.
// They are strings, because that is what a form and a URL hold.
export const emptyFilters = {
  city_id: "",
  neighborhood_id: "",
  min_price: "",
  max_price: "",
  min_area: "",
  max_area: "",
};

export type SearchFilters = typeof emptyFilters;

export function filtersFromUrl(params: URLSearchParams): SearchFilters {
  const filters = { ...emptyFilters };
  for (const name of Object.keys(filters) as (keyof SearchFilters)[]) {
    filters[name] = params.get(name) ?? "";
  }
  return filters;
}

export function withoutEmpty(filters: SearchFilters): Record<string, string> {
  return Object.fromEntries(
    Object.entries(filters).filter(([, value]) => value !== "")
  );
}
