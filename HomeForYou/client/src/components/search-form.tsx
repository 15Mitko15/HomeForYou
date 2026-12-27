import { Box, Button, MenuItem, TextField } from "@mui/material";
import { Controller, useForm } from "react-hook-form";
import { useCities } from "../contexts/citiesContext";
import { useNeighborhoods } from "../contexts/neighborhoodContext";
import { SearchFilters } from "../schemas/searchFilters";

interface SearchFormProps {
  initialFilters: SearchFilters;
  onSearch: (filters: SearchFilters) => void;
}

const numberFields = [
  ["min_price", "Min price"],
  ["max_price", "Max price"],
  ["min_area", "Min area (m²)"],
  ["max_area", "Max area (m²)"],
] as const;

export function SearchForm({ initialFilters, onSearch }: SearchFormProps) {
  const { register, control, handleSubmit, watch, setValue } =
    useForm<SearchFilters>({ defaultValues: initialFilters });

  const { cities } = useCities();
  const { neighborhoods } = useNeighborhoods();
  const cityId = watch("city_id");

  const neighborhoodOptions = neighborhoods.filter(
    ({ city_id }) => String(city_id) === cityId
  );

  // A select may only hold a value that is one of its options, and the options
  // are still loading at first.
  const known = (value: string, options: { id: number }[]) =>
    options.some(({ id }) => String(id) === value) ? value : "";

  return (
    <Box
      component="form"
      onSubmit={handleSubmit(onSearch)}
      sx={{
        display: "grid",
        gap: 2,
        gridTemplateColumns: { xs: "1fr", sm: "1fr 1fr", md: "repeat(4, 1fr)" },
      }}
    >
      <Controller
        name="city_id"
        control={control}
        render={({ field: { ref, value, onChange, ...field } }) => (
          <TextField
            {...field}
            inputRef={ref}
            select
            label="City"
            value={known(value, cities)}
            onChange={(event) => {
              onChange(event);
              setValue("neighborhood_id", "");
            }}
          >
            <MenuItem value="">Any city</MenuItem>
            {cities.map(({ id, name }) => (
              <MenuItem key={id} value={String(id)}>
                {name}
              </MenuItem>
            ))}
          </TextField>
        )}
      />

      <Controller
        name="neighborhood_id"
        control={control}
        render={({ field: { ref, value, ...field } }) => (
          <TextField
            {...field}
            inputRef={ref}
            select
            label="Neighborhood"
            value={known(value, neighborhoodOptions)}
            disabled={!cityId}
          >
            <MenuItem value="">Any neighborhood</MenuItem>
            {neighborhoodOptions.map(({ id, name }) => (
              <MenuItem key={id} value={String(id)}>
                {name}
              </MenuItem>
            ))}
          </TextField>
        )}
      />

      {numberFields.map(([name, label]) => (
        <TextField
          key={name}
          label={label}
          type="number"
          slotProps={{ htmlInput: { min: 0, max: 1_000_000_000 } }}
          {...register(name)}
        />
      ))}

      <Button
        variant="contained"
        type="submit"
        sx={{ gridColumn: { md: "span 2" }, minHeight: 56 }}
      >
        Search
      </Button>
    </Box>
  );
}
