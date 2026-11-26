package com.example.photoviewer

import android.content.Context
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.Paint
import android.graphics.Typeface
import android.util.AttributeSet
import android.view.View

// QODER-ADD: F1 draws the normalized bbox of the realtime event over the post image.
class BboxOverlayView @JvmOverloads constructor(
    context: Context,
    attrs: AttributeSet? = null,
    defStyleAttr: Int = 0
) : View(context, attrs, defStyleAttr) {

    private var normalizedBox: List<Double>? = null
    private var label: String = ""

    private val boxPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        style = Paint.Style.STROKE
        strokeWidth = 6f
        color = Color.parseColor("#FF3B30")
    }

    private val labelBgPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        style = Paint.Style.FILL
        color = Color.parseColor("#CCFF3B30")
    }

    private val labelPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        color = Color.WHITE
        textSize = 36f
        typeface = Typeface.DEFAULT_BOLD
    }

    fun setBox(box: List<Double>?, label: String?) {
        normalizedBox = box?.takeIf { it.size == 4 }
        this.label = label.orEmpty()
        invalidate()
    }

    override fun onDraw(canvas: Canvas) {
        super.onDraw(canvas)
        val box = normalizedBox ?: return

        val left = (box[0].coerceIn(0.0, 1.0) * width).toFloat()
        val top = (box[1].coerceIn(0.0, 1.0) * height).toFloat()
        val right = (box[2].coerceIn(0.0, 1.0) * width).toFloat()
        val bottom = (box[3].coerceIn(0.0, 1.0) * height).toFloat()

        canvas.drawRect(left, top, right, bottom, boxPaint)

        if (label.isNotEmpty()) {
            val textWidth = labelPaint.measureText(label)
            val textHeight = labelPaint.textSize
            var bgTop = top - textHeight - 12f
            if (bgTop < 0f) bgTop = top + 4f
            val bgWidth = textWidth + 24f
            var bgLeft = left
            if (bgLeft + bgWidth > width) bgLeft = width - bgWidth
            if (bgLeft < 0f) bgLeft = 0f
            canvas.drawRect(bgLeft, bgTop, bgLeft + bgWidth, bgTop + textHeight + 12f, labelBgPaint)
            canvas.drawText(label, bgLeft + 12f, bgTop + textHeight, labelPaint)
        }
    }
}