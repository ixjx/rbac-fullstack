import { dayjs } from 'element-plus'

export const timeFormatter = (row: any, column: any, time: string) => {
  return dayjs(time).format('YYYY-MM-DD HH:mm:ss')
}
