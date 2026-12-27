import {
  Box,
  CircularProgress,
  Container,
  Pagination,
  Typography,
} from "@mui/material";
import { useSearchParams } from "react-router-dom";
import { ErrorContainer } from "../components/errorContainer";
import { makeStyles } from "../components/make-styles";
import { PropertyList } from "../components/property-list";
import { SearchForm } from "../components/search-form";
import { useAsync } from "../hooks/useAsync";
import { filtersFromUrl, withoutEmpty } from "../schemas/searchFilters";
import { propertyService } from "../services/property";

const PAGE_SIZE = 10;
// The API only pages through the first 10,000 results.
const MAX_PAGE = 10_000 / PAGE_SIZE;

const styles = makeStyles({
  heroBox: {
    textAlign: "center",
    pt: 6,
    width: "100%",
  },
  searchContainer: {
    mt: 4,
    backgroundColor: "rgba(255,255,255,0.85)",
    p: 3,
    borderRadius: 2,
  },
  results: {
    display: "flex",
    flexDirection: "column",
    alignItems: "center",
    gap: 2,
    py: 6,
  },
});

export default function HomePage() {
  // The search lives in the URL, so it survives a refresh and can be shared.
  const [searchParams, setSearchParams] = useSearchParams();
  const filters = filtersFromUrl(searchParams);
  const query = withoutEmpty(filters);
  const requestedPage = Math.trunc(Number(searchParams.get("page"))) || 1;
  const page = Math.min(Math.max(1, requestedPage), MAX_PAGE);

  const { data, loading, error, reload } = useAsync(async () => {
    const { result } = await propertyService.search({
      ...query,
      page: String(page),
      page_size: String(PAGE_SIZE),
    });

    // Deleting the last listing on a page can leave it empty.
    const lastPage = Math.max(1, Math.ceil(result.total / PAGE_SIZE));
    if (page > lastPage) {
      setSearchParams({ ...query, page: String(lastPage) }, { replace: true });
    }

    return result;
  }, [searchParams.toString()]);

  const pageCount = Math.ceil((data?.total ?? 0) / PAGE_SIZE);

  return (
    <Box>
      <Box sx={styles.heroBox}>
        <Typography variant="h2" component="h1" fontWeight="bold">
          Find Your Dream Home
        </Typography>
        <Typography variant="h5" component="p" sx={{ mt: 2 }}>
          Buy or rent the perfect place for you
        </Typography>

        <Container maxWidth="md" sx={styles.searchContainer}>
          {/* The key resets the form when the URL changes, e.g. on Back. */}
          <SearchForm
            key={JSON.stringify(query)}
            initialFilters={filters}
            onSearch={(next) => setSearchParams(withoutEmpty(next))}
          />
        </Container>
      </Box>

      <Container maxWidth="md" sx={styles.results}>
        <Typography variant="h4" component="h2" fontWeight="bold">
          Listings
        </Typography>

        {!!error && (
          <ErrorContainer message="Could not load the listings. Please check your filters and try again." />
        )}
        {!data && loading && <CircularProgress />}
        {data && (
          <Typography color="text.secondary">
            {data.total === 0
              ? "No properties found."
              : `${data.total.toLocaleString("en-US")}${data.total_is_exact ? "" : "+"} found`}
          </Typography>
        )}

        {data && <PropertyList properties={data.items} onDeleted={reload} />}

        {pageCount > 1 && (
          <Pagination
            page={page}
            count={pageCount}
            onChange={(_, next) =>
              setSearchParams({ ...query, page: String(next) })
            }
          />
        )}
      </Container>
    </Box>
  );
}
