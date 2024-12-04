import { useCallback, useSyncExternalStore } from "react"
import { RecordPointer, ComponentsRecordTable } from "../schemas/recordMapSchemas"
import { loadDeletedInSpace } from "../loaders/loadDeletedInSpace"
import { useClientEnvironment } from "../services/clientEnvironment"
import { GetDeletedInSpaceArrayItem } from "../loaders/loadDeletedInSpace"

export function useTrashItems(spaceUuid: string): GetDeletedInSpaceArrayItem[] {
    const environment = useClientEnvironment()
  
    const loader = loadDeletedInSpace(environment, spaceUuid)
    if (!loader.resolved) throw loader.promise
  
    if (loader.value) {
      return loader.value
    } else {
      throw new Error('Loader resolved but no data found');
    }
}

