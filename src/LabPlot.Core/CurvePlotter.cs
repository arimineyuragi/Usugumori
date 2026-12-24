namespace LabPlot.Core;

/// <summary>
/// Adds a measured curve to a plot with the fastest plottable that still draws
/// it correctly. <c>SignalXY</c> reduces the points to what each pixel column
/// needs, so its cost follows the width of the plot rather than the number of
/// points, but it requires ascending X and is only used for plain lines.
/// </summary>
public static class CurvePlotter
{
    /// <summary>
    /// Adds <paramref name="xs"/> / <paramref name="ys"/> as a <c>SignalXY</c>
    /// when X runs strictly in one direction, every value is finite and no
    /// markers are drawn; as a <c>Scatter</c> otherwise. Descending X (NMR
    /// shifts, GPC molecular weights) is reversed into a copy.
    /// </summary>
    public static ScottPlot.IPlottable AddCurve(ScottPlot.Plot plot, double[] xs, double[] ys, bool showsMarkers)
    {
        var direction = showsMarkers || xs.Length != ys.Length ? 0 : GetDirection(xs, ys);
        if (direction == 0)
        {
            return plot.Add.Scatter(xs, ys);
        }

        if (direction < 0)
        {
            xs = Reversed(xs);
            ys = Reversed(ys);
        }

        return plot.Add.SignalXY(xs, ys);
    }

    /// <summary>
    /// 1 when X is strictly increasing, -1 when strictly decreasing, 0 when it
    /// is neither, has fewer than two points, or any value is not finite.
    /// </summary>
    public static int GetDirection(double[] xs, double[] ys)
    {
        if (xs.Length < 2 || !double.IsFinite(xs[0]) || !double.IsFinite(ys[0]))
        {
            return 0;
        }

        var direction = Math.Sign(xs[1] - xs[0]);
        for (var i = 1; i < xs.Length; i++)
        {
            if (!double.IsFinite(xs[i]) || !double.IsFinite(ys[i]) || Math.Sign(xs[i] - xs[i - 1]) != direction)
            {
                return 0;
            }
        }

        return direction;
    }

    /// <summary>Sets color, line width and marker size on either plottable.</summary>
    public static void ApplyStyle(ScottPlot.IPlottable curve, ScottPlot.Color color, float lineWidth, float markerSize)
    {
        if (curve is ScottPlot.IHasLine line)
        {
            line.LineColor = color;
            line.LineWidth = lineWidth;
        }

        if (curve is ScottPlot.IHasMarker marker)
        {
            marker.MarkerColor = color;
            marker.MarkerSize = markerSize;
        }
    }

    public static void SetLegendText(ScottPlot.IPlottable curve, string text)
    {
        if (curve is ScottPlot.IHasLegendText legend)
        {
            legend.LegendText = text;
        }
    }

    private static double[] Reversed(double[] values)
    {
        var copy = (double[])values.Clone();
        Array.Reverse(copy);
        return copy;
    }
}
