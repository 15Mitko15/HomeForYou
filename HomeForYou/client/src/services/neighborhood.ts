import { NeighborhoodSchema } from "../schemas/neighborhoodSchemas";
import { http } from "./http";

export class NeighborhoodService {
  async getAllNeighborhoods() {
    return await http.get<NeighborhoodSchema[]>("/neighborhoods/");
  }
}

export const neighborhoodService = new NeighborhoodService();
