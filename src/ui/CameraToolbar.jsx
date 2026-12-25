import { ActionIcon, Button, Group, Tooltip } from '@mantine/core'
import { motion } from 'motion/react'
import { Focus, Map, Minus, Plus } from 'lucide-react'
import styles from './MapOverlay.module.css'

export default function CameraToolbar({ onZoomOut, onZoomIn, onTopView, onReset }) {
  return (
    <Group component={motion.div} className={styles.toolbar} gap={4} wrap="nowrap"
      role="group" aria-label="地图视角"
      initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }}>
      <Tooltip label="缩小">
        <ActionIcon component={motion.button} variant="subtle" color="gray" size={40}
          aria-label="缩小" whileTap={{ scale: 0.88 }} onClick={onZoomOut}>
          <Minus size={18} />
        </ActionIcon>
      </Tooltip>
      <Tooltip label="放大">
        <ActionIcon component={motion.button} variant="subtle" color="gray" size={40}
          aria-label="放大" whileTap={{ scale: 0.88 }} onClick={onZoomIn}>
          <Plus size={18} />
        </ActionIcon>
      </Tooltip>
      <Button component={motion.button} variant="subtle" color="gray" leftSection={<Map size={18} />}
        whileTap={{ scale: 0.94 }} onClick={onTopView}>俯视</Button>
      <Button component={motion.button} leftSection={<Focus size={18} />}
        whileTap={{ scale: 0.94 }} onClick={onReset}>回到全图</Button>
    </Group>
  )
}
