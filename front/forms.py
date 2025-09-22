from django import forms

class PayFastPaymentForm(forms.Form):
    amount = forms.DecimalField(decimal_places=2, max_digits=10)
    item_name = forms.CharField(max_length=100)
    item_description = forms.CharField(widget=forms.Textarea)
