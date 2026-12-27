import { CitySchema } from "../schemas/citySchemas";
import { http } from "./http";

export class CityService {
  async getAllCities() {
    return await http.get<CitySchema[]>("/cities/");
  }
}

export const cityService = new CityService();
